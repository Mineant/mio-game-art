"""Expand a visually identified component tree into source-space regions by parent."""

import argparse
import json

from concept import describe, keys, load, rectangle


def expand(source, spec):
    ref = describe(source)
    if list(spec["size"]) != ref["size"]:
        raise ValueError("Measure the original full image")
    batches = []

    def visit(nodes, parent, left, top):
        keys(nodes)
        batch = {"parent": parent, "regions": [], "roles": {}}
        batches.append(batch)
        children = []
        for node in nodes:
            if set(node) - {
                "key",
                "role",
                "rect",
                "sprite",
                "assetRect",
                "crop",
                "grid",
                "children",
            }:
                raise ValueError("Unknown component field")
            role = node["role"]
            if role not in (
                "group",
                "image",
                "text",
                "control",
                "viewport",
                "template",
            ):
                raise ValueError("Unknown role")
            rows, cols, dx, dy = node.get("grid", [1, 1, 0, 0])
            if (
                any(type(n) != int or n < 1 for n in (rows, cols))
                or (cols > 1 and dx <= 0)
                or (rows > 1 and dy <= 0)
            ):
                raise ValueError("Invalid grid dimensions or pitch")
            if rows * cols > 1 and "crop" in node:
                raise ValueError("Crop one master and reuse its sprite")
            if role != "image" and any(
                k in node for k in ("sprite", "crop", "assetRect")
            ):
                raise ValueError("Use a separate image for decoration")
            if "rect" not in node and (
                "sprite" not in node or rows * cols > 1 or node.get("children")
            ):
                raise ValueError("Only a single leaf sprite can use search")
            for i in range(rows * cols):
                r, c = divmod(i, cols)
                key = node["key"] + (f"_{r}_{c}" if rows * cols > 1 else "")
                region = {
                    k: node[k] for k in ("sprite", "crop", "assetRect") if k in node
                }
                region["key"] = key
                if "rect" in node:
                    x, y, w, h = node["rect"]
                    x, y = left + x + c * dx, top + y + r * dy
                    region["rect"] = rectangle([x, y, w, h], ref["size"])
                    if node.get("children"):
                        children.append((node["children"], [*parent, key], x, y))
                batch["regions"].append(region)
                batch["roles"][key] = role
        keys(batch["regions"])
        for args in children:
            visit(*args)

    visit(spec["nodes"], [], 0, 0)
    return {"reference": ref, "excluded": spec.get("excluded", []), "batches": batches}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("tree")
    parser.add_argument("--batch", type=int)
    args = parser.parse_args()
    out = expand(args.source, load(args.tree))
    if args.batch is not None:
        if not 0 <= args.batch < len(out["batches"]):
            parser.error("Invalid batch index")
        out = out["batches"][args.batch]["regions"]
    print(json.dumps(out, indent=2))
