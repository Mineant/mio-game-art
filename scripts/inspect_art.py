"""Inspect image hashes, dimensions and alpha without changing source files."""

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("images", type=Path, nargs="+")
parser.add_argument("--visible-alpha", type=int, default=8)
args = parser.parse_args()
if not 1 <= args.visible_alpha <= 255:
    parser.error("--visible-alpha must be between 1 and 255")

assets = []
for requested_path in args.images:
    path = requested_path.resolve(strict=True)
    with Image.open(path) as original:
        alpha = original.convert("RGBA").getchannel("A")
        histogram = alpha.histogram()
        alpha_extrema = alpha.getextrema()
        nonzero_bounds = alpha.getbbox()
        visible = alpha.point(lambda value: 255 if value >= args.visible_alpha else 0)
        bounds = visible.getbbox()
        width, height = original.size
        edge_boxes = {
            "left": (0, 0, 1, height),
            "top": (0, 0, width, 1),
            "right": (width - 1, 0, width, height),
            "bottom": (0, height - 1, width, height),
        }
        assets.append({
            "file": str(path),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size": [width, height],
            "mode": original.mode,
            "alpha_extrema": list(alpha_extrema),
            "has_transparency": alpha_extrema[0] < 255,
            "fully_transparent_pixels": histogram[0],
            "nonzero_bbox": list(nonzero_bounds) if nonzero_bounds else None,
            "visible_alpha_threshold": args.visible_alpha,
            "visible_bbox": list(bounds) if bounds else None,
            "visible_padding_ltrb": [
                bounds[0], bounds[1], width - bounds[2], height - bounds[3]
            ] if bounds else None,
            "edge_alpha_max": {
                edge: alpha.crop(box).getextrema()[1]
                for edge, box in edge_boxes.items()
            },
        })

print(json.dumps({"assets": assets}, ensure_ascii=False, indent=2))
