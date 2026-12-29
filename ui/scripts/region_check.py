"""Compare every declared concept region with a same-size native capture."""

import argparse
import hashlib
import json
import math

import numpy as np
from PIL import Image

from concept import describe, keys, load, rectangle


def pixels(path):
    with Image.open(path) as image:
        if image.getexif().get(274, 1) != 1:
            raise ValueError("Normalize orientation before measuring")
        return np.asarray(image.convert("RGBA"), dtype=np.int16)


def check(spec, capture, review=None):
    ref = spec["reference"]
    if describe(ref["path"]) != ref:
        raise ValueError("Original concept changed")
    source, actual = pixels(ref["path"]), pixels(capture)
    if source.shape != actual.shape:
        raise ValueError("Capture must match original dimensions")
    rows = spec["regions"]
    keys(rows)
    if len(rows) < 2:
        raise ValueError("Split the screen into named regions")
    covered = np.zeros(source.shape[:2], dtype=bool)
    delta = np.abs(source - actual)
    digest = hashlib.sha256(json.dumps(spec, sort_keys=True).encode())
    digest.update(actual.tobytes())
    snapshot = digest.hexdigest()
    if review is not None and review["snapshot"] != snapshot:
        raise ValueError("Stale review for a different concept, region list or render")
    decisions = review["decisions"] if review is not None else {}
    if decisions.keys() - {r["key"] for r in rows}:
        raise ValueError("Unknown region in review")
    results = []
    for row in rows:
        name = row["key"]
        if set(row) - {"key", "rect", "expect", "max_mae"}:
            raise ValueError(f"Unknown setting for {name}")
        x, y, w, h = rectangle(row["rect"], ref["size"])
        if not all(type(v) is int for v in row["rect"]) or not row["expect"].strip():
            raise ValueError(f"Need integer bounds and visual criteria for {name}")
        covered[y:y+h, x:x+w] = True
        crop = delta[y:y+h, x:x+w]
        rgb = float(crop[:, :, :3].mean())
        alpha = float(crop[:, :, 3].mean())
        limit = row.get("max_mae", 255)
        if type(limit) not in (float, int) or not math.isfinite(limit) or not 0 <= limit <= 255:
            raise ValueError(f"Invalid error limit for {name}")
        decision = decisions.get(name, {})
        status = decision.get("status", "pending")
        if status not in ("pending", "match", "mismatch"):
            raise ValueError(f"Invalid review for {name}")
        note = decision.get("note", "")
        if status != "pending" and not note.strip():
            raise ValueError(f"Missing visual evidence for {name}")
        if max(rgb, alpha) > limit:
            status = "over_limit"
        results.append(dict(row, rgb_mae=rgb, alpha_mae=alpha,
                            changed=int(np.any(crop, axis=2).sum()), status=status, note=note))
    if not covered.all():
        y, x = np.unravel_index(covered.argmin(), covered.shape)
        raise ValueError(f"Unreviewed pixels starting at {x},{y}")
    return dict(snapshot=snapshot, reference=ref, capture=str(capture), regions=results,
                passed=all(r["status"] == "match" for r in results))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--init", action="store_true", help="Create a blank manifest from the concept")
    cli.add_argument("spec", help="Region manifest, or original image with --init")
    cli.add_argument("capture", nargs="?")
    cli.add_argument("--review")
    args = cli.parse_args()
    try:
        if args.init:
            if args.capture or args.review:
                cli.error("Use --init with the concept only")
            print(json.dumps({"reference": describe(args.spec), "regions": []}, indent=2))
            return 0
        if not args.capture:
            cli.error("Provide a capture")
        result = check(load(args.spec), args.capture, load(args.review) if args.review else None)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        cli.error(str(error))
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
