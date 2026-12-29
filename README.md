# Mio Game Art

**Give your coding agent a UI image. Get editable game UI in Unity, Unreal or Godot.**

[Compare all three engines](https://mineant.github.io/mio-game-art/?compare=1) · [Install](#install) · [Engine support](#engine-support) · [繁體中文](README.zh-Hant.md)

[![Skywhale Compass concept and native Unity, Unreal and Godot renders. Three close-ups show the feather stack removed, replaced with shards and restored.](docs/skywhale/skywhale.gif)](https://mineant.github.io/mio-game-art/?compare=1)

## Try the empty slot test

[Remove the feather](https://mineant.github.io/mio-game-art/#test) in the second slot. Its icon and quantity disappear. The frame and the other 24 slots stay put. Replace it with ember shards, then restore it.

We built this inventory from [one generated concept](docs/skywhale/concept.webp) using a clean panel sheet, shaded slot frames, a transparent item atlas and six independently editable controller prompts. Each engine rendered all four states at 1672 × 941. In every build, only the tested slot changed and the restored frame matched its own starting frame pixel for pixel. Click the image and drag the divider to inspect differences in the type and redrawn icons.

[Compare the controller bar](https://mineant.github.io/mio-game-art/#prompts) across all three engines. Each prompt has its own glyph and label. The controls are visual examples. The demo accepts clicks on inventory slots.

The [region check](ui/references/region-check.md) compares each capture with the original concept. This example covers [70 regions](docs/skywhale/regions.json), including every inventory cell, stat row and footer prompt. Review the observations for [Unity](docs/skywhale/unity-review.json), [Unreal](docs/skywhale/unreal-review.json) or [Godot](docs/skywhale/godot-review.json).

| Native render | Empty | Replaced |
| --- | --- | --- |
| [Unity uGUI](docs/skywhale/unity-filled.webp) | [Empty slot](docs/skywhale/unity-empty.webp) | [Ember shards](docs/skywhale/unity-replaced.webp) |
| [Unreal UMG](docs/skywhale/unreal-filled.webp) | [Empty slot](docs/skywhale/unreal-empty.webp) | [Ember shards](docs/skywhale/unreal-replaced.webp) |
| [Godot Control](docs/skywhale/godot-filled.webp) | [Empty slot](docs/skywhale/godot-empty.webp) | [Ember shards](docs/skywhale/godot-replaced.webp) |

Equip, sorting and category tabs have no gameplay bindings. The decorative panels and whale are painted art. The skill helps an agent build your UI. You supply project rules, gameplay data and bindings.

## See the objects in the editor

Mio Game Art helps your agent separate the artwork, convert screen coordinates to positions inside each parent, and build the interface in your editor.

Watch the Elowen editor walkthrough for [Unity](https://mineant.github.io/mio-game-art/?engine=unity#demo), [Unreal](https://mineant.github.io/mio-game-art/?engine=unreal#demo) or [Godot](https://mineant.github.io/mio-game-art/?engine=godot#demo).

## Install

For Codex, run this in your project root. For a personal install, use ~/.agents/skills/mio-game-art as the destination.

~~~sh
git clone https://github.com/Mineant/mio-game-art.git .agents/skills/mio-game-art
~~~

Check the [engine setup](#engine-support), start a new session and attach artwork you have permission to use. Try this prompt.

~~~text
$mio-game-art Detect the UI system in this project. Rebuild the attached inventory
in a new scene or widget. Keep the current screen untouched. Show the placement
plan first. Build one slot with a separate frame, icon and count. Remove its item
and restore it. Check the result in the engine before making the full grid.
~~~

## Engine support

All three adapters ship with the skill. The target editor and its prerequisites must be available locally.

| Setup | What the bundled adapter does | Tested environment |
| --- | --- | --- |
| [Unity uGUI](ui/references/unity.md) | Positions objects and creates groups and single-sprite Images on an active Screen Space Overlay Canvas on the primary display. The CLI uses Funplay MCP. Additional Editor code can wire text, atlas regions and buttons. | Unity 2022.3.62f3c1 |
| [Unreal UMG](ui/references/unreal.md) | Builds new Widget Blueprints with a scale-to-fit canvas. The included editor plugin needs a Windows C++ project, a compatible compiler and Python 3. | Unreal 5.9.0 |
| [Godot Control](ui/references/godot.md) | Creates a new .tscn scene with native controls using the Godot editor CLI and GDScript. | Godot 4.7.1 on Windows |

For another engine, the agent can [write and verify an adapter](ui/references/author-adapter.md) if editor APIs allow it. For web games, use the [browser workflow](playbooks/selected-screen-verification.md).

## How it works

1. [Separate the layers](ui/decomposition.md). Keep clean assets and regenerate obscured surfaces with ImageGen when needed. Preserve text as labels.
2. [Measure the layout](ui/references/concept.md). Record rectangles in source pixels and keep trim offsets so transparent padding does not shift an icon.
3. [Apply and verify](ui/adapter.md). Convert the plan to local coordinates, read the saved objects back and compare an actual render. Check other aspect ratios and input behavior in your project.

Use an agent that reads [SKILL.md](SKILL.md). Many guides use Traditional Chinese. Generating new art requires ImageGen access. For the optional Python helpers, use a Python 3.11 virtual environment in the skill folder.

~~~sh
python -m pip install -r requirements.txt
python -m unittest discover -s ui/scripts
python -m unittest discover -s tests
python ui/scripts/concept.py --help
~~~

[Offline tests](https://github.com/Mineant/mio-game-art/actions/workflows/test.yml) cover the helpers and distribution. [Report an issue](https://github.com/Mineant/mio-game-art/issues) with your engine version and reproduction steps. Remove private paths and assets first.

## Other art workflows

[Art review](playbooks/visual-audit.md) · [Isolated assets](playbooks/isolated-assets.md) · [Character portraits](playbooks/character-portrait.md) · [Narrative CG](playbooks/narrative-cg.md) · [Unity VFX](playbooks/vfx-workflows.md)
