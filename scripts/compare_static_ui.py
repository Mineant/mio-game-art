"""Capture the selected frame, browser composite and isolated art at identical coordinates."""

import argparse
import hashlib
import io
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright


def png_hash(path):
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"Expected a PNG: {path}")
    return hashlib.sha256(data).hexdigest()


def read_inventory(path, reference):
    layers = {}
    seen_ids = set()
    frame_pixels = reference.tobytes()
    for entry in json.loads(path.read_text(encoding="utf-8-sig")):
        name = entry["id"]
        image = (path.parent / entry["image"]).resolve(strict=True)
        source = (path.parent / entry["source"]).resolve(strict=True)
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", name) or name.casefold() in seen_ids:
            raise ValueError(f"Use a unique filename-safe asset ID: {name}")
        if image in layers:
            raise ValueError(f"List a shared PNG once with its used regions: {image}")
        digest = png_hash(source)
        if png_hash(image) != digest:
            raise ValueError(f"{name}: page PNG differs from the recorded original {source}")
        with Image.open(image) as artwork:
            if artwork.size == reference.size and artwork.convert("RGBA").tobytes() == frame_pixels:
                raise ValueError(f"{name}: the complete reference was supplied as page art")
        boxes = []
        for x, y, width, height in entry["regions"]:
            if not (0 <= x < x + width <= reference.width and 0 <= y < y + height <= reference.height):
                raise ValueError(f"{name}: region outside the reference frame")
            boxes.append((x, y, x + width, y + height))
        if not boxes:
            raise ValueError(f"{name}: supply a visible reference region")
        seen_ids.add(name.casefold())
        layers[image] = (name, source, boxes, digest)
    if not layers:
        raise ValueError("The frame needs an inventory of its artwork")
    return layers


def read_page_images(stage):
    other_paint = stage.evaluate("""root => {
        for (const node of [root, ...root.querySelectorAll('*')]) {
            if (!node.checkVisibility({opacityProperty: true, visibilityProperty: true})) continue;
            if (node.matches('canvas, video, svg image')) return node.localName;
            for (const pseudo of [null, '::before', '::after']) {
                const css = getComputedStyle(node, pseudo);
                if (pseudo && (css.content === 'none' || css.content === 'normal')) continue;
                for (const prop of ['backgroundImage', 'borderImageSource', 'maskImage', 'content']) {
                    if (css[prop]?.includes('url(')) return (node.id || node.localName) + ' ' + prop;
                }
            }
        }
        return null;
    }""")
    if other_paint:
        raise ValueError(f"Stage artwork outside img elements needs a matching layer capture: {other_paint}")
    nodes = stage.locator("img").evaluate_all("""nodes => nodes.map((node, index) => ({
        index, src: node.currentSrc || node.src, loaded: node.complete && node.naturalWidth > 0,
        visible: node.checkVisibility({opacityProperty: true, visibilityProperty: true})
    }))""")
    uses = defaultdict(list)
    for node in nodes:
        if not node["visible"]:
            continue
        url = urlsplit(node["src"])
        if not node["loaded"] or url.scheme != "file":
            raise ValueError(f"Expected a loaded local PNG in the page: {node['src']}")
        local = ("//" + url.netloc if url.netloc and url.netloc != "localhost" else "") + url.path
        uses[Path(url2pathname(local)).resolve()].append(node["index"])
    return uses


def capture(stage, transparent=False):
    shot = stage.screenshot(omit_background=transparent, animations="disabled")
    with Image.open(io.BytesIO(shot)) as image:
        return image.convert("RGBA")


def comparison(reference, browser, layer, box):
    w, h = box[2] - box[0], box[3] - box[1]
    tile = 10
    checker = Image.new("RGB", (w, h), "#888888")
    paint = ImageDraw.Draw(checker)
    for y in range(0, h, tile):
        for x in range((y // tile % 2) * tile, w, tile * 2):
            paint.rectangle((x, y, x + tile - 1, y + tile - 1), fill="#a8a8a8")
    sample = reference.crop(box)
    reference_panel = Image.new("RGB", (w, h), "white")
    reference_panel.paste(sample, mask=sample.getchannel("A"))
    isolated = layer.crop(box)
    checker.paste(isolated, mask=isolated.getchannel("A"))
    col_width = max(w, 76)
    sheet = Image.new("RGB", (3 * col_width, h + 22), "#242428")
    draw = ImageDraw.Draw(sheet)
    for i, (label, panel) in enumerate((
        ("Reference", reference_panel), ("Browser", browser.crop(box)), ("Layer", checker)
    )):
        left = i * col_width
        draw.text((left + 3, 3), label, fill="white")
        sheet.paste(panel, (left + (col_width - w) // 2, 22))
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("reference", "html", "inventory", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--stage", default="main", help="CSS selector for the game frame")
    args = parser.parse_args()
    with Image.open(args.reference) as opened:
        reference = opened.convert("RGBA")
    layers = read_inventory(args.inventory, reference)
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("Use an empty evidence directory for this capture")
    report = {}
    empty_regions = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": reference.width, "height": reference.height},
                                device_scale_factor=1)
        page.goto(args.html.resolve(strict=True).as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready")
        stage = page.locator(args.stage)
        if stage.count() != 1:
            raise ValueError(f"Expected exactly one stage for {args.stage}")
        stage.locator("img").evaluate_all(
            "nodes => Promise.all(nodes.filter(n => n.checkVisibility()).map(n => n.decode()))"
        )
        changing = stage.evaluate("""root => {
            if (root.getAnimations({subtree: true}).some(a => a.playState === 'running')) return 'animation';
            const controls = 'a[href], button:enabled, input:enabled, select:enabled, textarea:enabled, [contenteditable=true]';
            return [...root.querySelectorAll(controls)].find(n =>
                !n.closest('[inert]') && n.checkVisibility({opacityProperty: true, visibilityProperty: true})
            )?.localName;
        }""")
        if changing:
            raise ValueError(f"Freeze the game stage for static review: {changing}")
        uses = read_page_images(stage)
        if layers.keys() != uses.keys():
            missing = sorted(str(path) for path in layers.keys() - uses.keys())
            extra = sorted(str(path) for path in uses.keys() - layers.keys())
            raise ValueError(f"PNG inventory differs from the browser. Missing: {missing}. Unlisted: {extra}")
        composite = capture(stage)
        if reference.size != composite.size:
            raise ValueError(f"Reference {reference.size} and browser stage {composite.size} must match")
        args.output.mkdir(parents=True, exist_ok=True)
        composite.save(args.output / "browser.png")

        stage.evaluate("""node => {
            node.setAttribute('data-mio-stage', '');
            for (let p = node; p; p = p.parentElement) p.setAttribute('data-mio-shell', '');
        }""")
        page.add_style_tag(content="""
            [data-mio-shell] { background: transparent !important; box-shadow: none !important; }
            [data-mio-shell]::before, [data-mio-shell]::after,
            [data-mio-stage] *, [data-mio-stage] *::before, [data-mio-stage] *::after {
                visibility: hidden !important;
            }
            [data-mio-stage] img[data-mio-focus] { visibility: visible !important; }
        """)
        for path, (name, source, boxes, digest) in layers.items():
            stage.locator("img").evaluate_all("""(nodes, indices) => nodes.forEach((node, i) =>
                node.toggleAttribute('data-mio-focus', indices.includes(i)))""", uses[path])
            isolated = capture(stage, transparent=True)
            if isolated.size != composite.size:
                raise ValueError(f"{name}: stage size changed during isolation")
            sheets = []
            for n, box in enumerate(boxes, 1):
                filename = f"{name}-{n}.png"
                comparison(reference, composite, isolated, box).save(args.output / filename)
                sheets.append(filename)
                if isolated.getchannel("A").crop(box).getbbox() is None:
                    empty_regions.append(filename)
            report[name] = {"image": str(path), "source": str(source), "sha256": digest,
                            "uses": len(uses[path]), "sheets": sheets}
    (args.output / "capture.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                                              encoding="utf-8")
    if empty_regions:
        raise ValueError(f"Isolated art is empty in the reference region. Inspect {empty_regions}")
    print(f"Captured {len(report)} assets in {sum(len(ids) for ids in uses.values())} image nodes.")


if __name__ == "__main__":
    main()
