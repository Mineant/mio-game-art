"""Approved concept -> crop manifest -> screen rectangles or Unity plan. Never applies."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw


def load(path):
    return json.loads(Path(path).read_bytes())


def describe(path):
    file = Path(path)
    if (
        file.is_absolute()
        or ".." in file.parts
        or not file.resolve().is_relative_to(Path.cwd())
    ):
        raise ValueError("Expected a project-relative image path")
    with Image.open(file) as image:
        if image.getexif().get(274, 1) != 1:
            raise ValueError("Normalize orientation before measuring")
        return {
            "path": file.as_posix(),
            "size": list(image.size),
            "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
        }


def rectangle(values, size):
    if len(values) != 4 or not all(
        type(v) in (int, float) and math.isfinite(v) for v in values
    ):
        raise ValueError("Expected [left, top, width, height]")
    x, y, w, h = values
    if (
        min(x, y) < 0
        or min(w, h) <= 0
        or x + w > size[0] + 1e-6
        or y + h > size[1] + 1e-6
    ):
        raise ValueError(f"Invalid crop {values} for {size}")
    return values


def keys(rows):
    names = [r["key"] for r in rows]
    if (
        not names
        or len(set(names)) != len(names)
        or any(not isinstance(k, str) or not k.strip() or "/" in k for k in names)
    ):
        raise ValueError("Expected distinct nonempty layer keys")


def search(image, sprite, scales):
    import numpy as np
    from matcher import locate

    with Image.open(sprite) as layer:
        bgra = np.asarray(layer.convert("RGBA"))[:, :, [2, 1, 0, 3]]
        return locate(np.asarray(image)[:, :, ::-1], bgra, scales)[1]


def record(source, rows, overlay, search_size=None, scales=(1.0,)):
    keys(rows)
    ref = describe(source)
    original = Image.open(source).convert("RGB")
    image = original.resize(search_size) if search_size else original
    preview = original.copy()
    draw = ImageDraw.Draw(preview)
    layers = []
    for i, row in enumerate(rows, 1):
        if set(row) - {"key", "sprite", "rect", "assetRect", "crop"}:
            raise ValueError(f"Unexpected input fields for {row['key']}")
        key = row["key"]
        item = {"key": key}
        layers.append(item)
        rect = row.get("rect")
        if rect is not None:
            item.update(rect=rectangle(rect, original.size), origin="source")
        if "crop" in row:
            if (
                "sprite" in row
                or "assetRect" in row
                or not rect
                or any(type(n) != int for n in rect)
            ):
                raise ValueError("Direct crops need integer source bounds only")
            x, y, w, h = rect
            path = Path(row["crop"])
            if (
                path.is_absolute()
                or not path.resolve().is_relative_to(Path.cwd())
                or path.suffix.lower() != ".png"
                or (w, h) == original.size
            ):
                raise ValueError("Expected a new project PNG for one isolated element")
            with Image.open(source) as src, path.open("xb") as stream:
                src.convert("RGBA").crop((x, y, x + w, y + h)).save(
                    stream, format="PNG"
                )
            item["origin"] = "crop"
        if "sprite" in row or "crop" in row:
            asset = item["asset"] = describe(row.get("sprite", row.get("crop")))
            if asset["sha256"] == ref["sha256"]:
                raise ValueError("Reference cannot be a UI layer")
            if "assetRect" in row:
                if rect is None:
                    raise ValueError("Search uses the whole sprite")
                item["assetRect"] = rectangle(row["assetRect"], asset["size"])
        if rect is None:
            match = item["match"] = search(image, item["asset"]["path"], scales)
            if "candidate" not in match:
                continue
            rect = match["candidate"] = [
                v * a / b
                for v, a, b in zip(
                    match["candidate"], original.size * 2, image.size * 2
                )
            ]
        x, y, w, h = rect
        color = (
            "cyan"
            if "origin" in item
            else "orange"
            if match["reason"] == "review"
            else "red"
        )
        draw.rectangle((x, y, x + w - 1, y + h - 1), outline=color, width=3)
        draw.text(
            (x + 3, y + 3), str(i), fill=color, stroke_width=2, stroke_fill="black"
        )
    with Path(overlay).open("xb") as out:
        preview.save(out, format="PNG")
    return {"version": 1, "reference": ref, "layers": layers}


def check(doc):
    if doc["version"] != 1:
        raise ValueError("Unknown manifest version")
    keys(doc["layers"])
    for image in [doc["reference"]] + [
        r["asset"] for r in doc["layers"] if "asset" in r
    ]:
        if describe(image["path"]) != image:
            raise ValueError("Changed image " + image["path"])


def review(doc, names):
    check(doc)
    pending = {r["key"]: r for r in doc["layers"] if "rect" not in r}
    for key in names:
        row = pending.pop(key)
        if row["match"]["reason"] != "review":
            raise ValueError(f"{key} needs independent source bounds")
        row.update(rect=row["match"]["candidate"], origin="reviewed")
    return doc


def boxes(doc, size, fit):
    check(doc)
    rectangle([0, 0, *size], size)
    W, H = doc["reference"]["size"]
    sx, sy = size[0] / W, size[1] / H
    if fit == "contain":
        sx = sy = min(sx, sy)
    elif fit != "stretch":
        raise ValueError(fit)
    result = []
    for row in doc["layers"]:
        if row.get("origin") not in ("source", "crop", "reviewed"):
            raise ValueError("Unresolved layer " + row["key"])
        x, y, w, h = rectangle(row["rect"], (W, H))
        if "assetRect" in row:
            dims = row["asset"]["size"]
            a, b, c, d = rectangle(row["assetRect"], dims)
            x, y, w, h = x - a * w / c, y - b * h / d, dims[0] * w / c, dims[1] * h / d
        change = {
            "name": row["key"],
            "box": [
                (size[0] - W * sx) / 2 + x * sx,
                (size[1] - H * sy) / 2 + y * sy,
                w * sx,
                h * sy,
            ],
        }
        if "asset" in row:
            change["sprite"] = row["asset"]["path"]
        result.append(change)
    return result


def unity(doc, snap, parent, fit, verify=False):
    rows = snap["rows"]
    if not any(r["id"] == parent and r["active"] for r in rows):
        raise ValueError("Missing or inactive parent")
    changes = boxes(doc, (snap["width"], snap["height"]), fit)
    errors = {}
    for change in changes:
        name = change["name"]
        found = [r for r in rows if r["parent"] == parent and r["name"] == name]
        if verify:
            if (
                len(found) != 1
                or not found[0]["active"]
                or found[0]["sprite"] != change.get("sprite", "")
            ):
                raise ValueError("Missing, inactive or ambiguous layer " + name)
            errors[name] = max(
                abs(a - b) for a, b in zip(change["box"], found[0]["box"])
            )
        elif found:
            raise ValueError(
                "Existing child, inspect and bind by ID separately " + name
            )
        else:
            change["parent"] = parent
    if verify:
        return {"maxErrorPx": max(errors.values()), "errors": errors}
    return {
        "op": "plan",
        "root": snap["root"],
        "snapshot": snap["snapshot"],
        "changes": changes,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="cmd", required=True)
    p = commands.add_parser("record")
    p.add_argument("reference")
    p.add_argument("regions")
    p.add_argument("overlay")
    p.add_argument("--search-size", type=int, nargs=2)
    p.add_argument("--scales", type=float, nargs="+", default=[1.0])
    p = commands.add_parser("review")
    p.add_argument("manifest")
    p.add_argument("keys", nargs="+")
    for cmd in ("boxes", "plan", "verify"):
        p = commands.add_parser(cmd)
        p.add_argument("manifest")
        p.add_argument("--fit", choices=("contain", "stretch"), default="contain")
        if cmd == "boxes":
            p.add_argument("size", nargs=2, type=int)
        else:
            p.add_argument("snapshot")
            p.add_argument("parent", type=int)
    a = cli.parse_args()
    if a.cmd == "record":
        out = record(a.reference, load(a.regions), a.overlay, a.search_size, a.scales)
    elif a.cmd == "review":
        out = review(load(a.manifest), a.keys)
    elif a.cmd == "boxes":
        out = boxes(load(a.manifest), a.size, a.fit)
    else:
        out = unity(
            load(a.manifest), load(a.snapshot), a.parent, a.fit, a.cmd == "verify"
        )
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
