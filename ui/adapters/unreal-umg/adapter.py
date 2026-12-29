"""Convert capture pixels to UMG canvas offsets, only for new fixed-layout assets."""

import argparse
import hashlib
import json
import math
import re
from pathlib import Path


def read(path):
    return json.loads(path.read_bytes())


def stamp(root, paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.relative_to(root).as_posix().encode())
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def convert(plan):
    w, h = plan["size"]
    if min(w, h) <= 0:
        raise ValueError("empty root")
    roots = {"": ("Design", [0, 0, w, h])}
    ids = set()
    result = []
    for r in plan["nodes"]:
        key, parent, box = r["id"], r["parent"], r["box"]
        if parent not in roots or not key.startswith("/") or key.rsplit("/", 1)[0] != parent:
            raise ValueError(key)
        if len(box) != 4 or not all(map(math.isfinite, box)) or min(box[2:]) <= 0:
            raise ValueError(key)
        if r["kind"] not in ("image", "group", "progress", "text"):
            raise ValueError(key)
        if r.get("asset") and r["asset"] not in plan["sprites"]:
            raise ValueError(key)
        name = re.sub("[^a-zA-Z0-9_]", "_", key[1:])
        if (
            not name
            or name.lower() in ids
            or name.lower() in ("none", "design", "fit", "surface")
        ):
            raise ValueError(key)
        ids.add(name.lower())
        owner, b = roots[parent]
        if r["kind"] == "group":
            roots[key] = (name, box)
        result.append(
            dict(
                r,
                name=name,
                owner=owner,
                local=[box[0] - b[0], box[1] - b[1], *box[2:]],
            )
        )
    return result


def validate(plan):
    if not plan["nodes"] or not all(
        math.isfinite(x) and 0 < x <= 65536 for x in plan["size"]
    ):
        raise ValueError("Invalid design size or empty widget tree")
    sprites = plan.get("sprites", {})
    if len({k.lower() for k in sprites}) != len(sprites):
        raise ValueError("Sprite names must be unique ignoring case")
    for key, sprite in sprites.items():
        if not all(re.fullmatch(r"[A-Za-z0-9_]+", x) for x in (key, sprite["sheet"])):
            raise ValueError(key)
        x, y, w, h = sprite["rect"]
        if (
            not all(type(n) is int and 0 <= n <= 32768 for n in (x, y, w, h))
            or min(w, h) == 0
        ):
            raise ValueError(key)
    for r in plan["nodes"]:
        if r["kind"] == "progress" and (
            not r.get("asset") or not 0 <= r["fraction"] <= 1
        ):
            raise ValueError(r["id"])
        if r["kind"] == "text" and not (
            isinstance(r["value"], str) and 1 <= r["size"] <= 1024
        ):
            raise ValueError(r["id"])
    if not re.fullmatch(
        r"/Script/[A-Za-z0-9_]+[.][A-Za-z0-9_]+",
        plan.get("parentClass", "/Script/UMG.UserWidget"),
    ):
        raise ValueError("Expected native UserWidget class")
    return convert(plan)


def main():
    import os
    import shutil
    import subprocess

    cli = argparse.ArgumentParser()
    cli.add_argument(
        "op", choices=["install", "probe", "plan", "apply", "inspect", "verify"]
    )
    cli.add_argument("project", type=Path)
    cli.add_argument("--target", default="WBP_Mio")
    cli.add_argument("--source", default="plan.json")
    cli.add_argument("--engine", default=os.environ.get("UE_ROOT"))
    args = cli.parse_args()
    file = args.project.resolve(strict=True)
    root = file.parent
    target = args.target
    if (
        file.suffix != ".uproject"
        or not re.fullmatch("WBP_[A-Za-z0-9_]+", target)
        or not re.fullmatch(r"[A-Za-z0-9_-]+\.json", args.source)
    ):
        cli.error("Specify a .uproject, WBP_ name and simple JSON file name")
    meta = read(file)
    version = meta.get("EngineAssociation")
    if version != "5.9":
        cli.error("This adapter targets Unreal 5.9")
    plugin = root / "Plugins/MioUMG"
    if args.op == "install":
        if plugin.exists():
            cli.error("Plugin directory already exists. Refusing to overwrite.")
        if any(p.get("Name") == "MioUMG" and not p.get("Enabled") for p in meta.get("Plugins", [])):
            cli.error("The project has explicitly disabled MioUMG")
        shutil.copytree(
            Path(__file__).with_name("MioUMG"),
            plugin,
            ignore=shutil.ignore_patterns("Binaries", "Intermediate"),
        )
        print("Build the project Editor target before running probe.")
        return
    base = root / "Saved/MioUI"
    job = base / (target + ".json")
    dst = root / "Content/MioUI"
    bp = dst / (target + ".uasset")
    if args.op in ("plan", "apply"):
        src = root / "SourceArt"
        source = read(src / args.source)
        source.setdefault("sprites", {})
        nodes = validate(source)
        sheets = {src / (r["sheet"] + ".png") for r in source["sprites"].values()}
        if any(not f.is_file() for f in sheets):
            raise ValueError("Missing PNG sheet")
        snapshot = stamp(
            root, [file, src / args.source, *sheets, *dst.rglob("*.uasset")]
        )
        data = dict(source, nodes=nodes, target=target, snapshot=snapshot)
        if args.op == "plan":
            base.mkdir(parents=True, exist_ok=True)
            job.write_text(json.dumps(data, indent=1, allow_nan=False), encoding="utf8")
            print(
                job,
                len(nodes),
                "nodes",
                "inspect existing" if bp.exists() else "create",
            )
            return
        if read(job) != data:
            raise SystemExit("Stale plan. Inspect the target before replanning.")
        if not bp.exists() and (dst / (target + "_Art")).exists():
            cli.error(
                "Partial content exists. Check the previous run before using a fresh target."
            )
    if not args.engine:
        cli.error("Set UE_ROOT or --engine to the UE_5.9 directory")
    ue = Path(args.engine) / "Engine"
    exe = ue / "Binaries/Win64/UnrealEditor-Cmd.exe"
    if not exe.is_file():
        cli.error("Unreal Editor missing")
    if not (plugin / "Binaries/Win64/UnrealEditor-MioEditor.dll").exists():
        cli.error("Build the project editor with the MioUMG plugin enabled")
    if args.op != "probe" and read(job)["target"] != target:
        cli.error("Wrong target")
    base.mkdir(parents=True, exist_ok=True)
    log = base / (target + "-" + args.op + ".log")
    cmd = [
        str(exe),
        str(file),
        "-run=MioUMG",
        "-Mode=" + args.op,
        "-MioJob=" + target,
        "-unattended",
        "-nop4",
        "-nosplash",
        "-nullrhi",
        "-nosound",
        "-NoShaderCompile",
        "-NoAssetRegistryCache",
        "-abslog=" + str(log),
    ]
    code = subprocess.call(cmd, cwd=root, stdout=subprocess.DEVNULL)
    lines = log.read_text(encoding="utf8", errors="replace").splitlines()
    for line in lines:
        if "MIO " in line or ": Error:" in line:
            print(line)
    if code or not any("MIO " + args.op + " |" in line for line in lines):
        raise SystemExit(f"Unreal operation failed ({code}). Inspect {log}")


if __name__ == "__main__":
    main()
