# Mio Game Art

**Turn one reference image into editable game UI. Unity uGUI and Unreal UMG adapters are included.**

Your AI agent sees pixels. Your engine needs a hierarchy, local coordinates and scaling rules. Mio Game Art helps the agent split artwork into layers and place them in native components you can edit. No HTML mockup required.

[Unity demo](https://mineant.github.io/mio-game-art/#demo) · [Unreal demo](https://mineant.github.io/mio-game-art/?engine=unreal#demo) · [Install](#install) · [Engine support](#engine-support) · [繁體中文](README.zh-Hant.md)

| Unity · uGUI | Unreal · UMG |
|:---:|:---:|
| [![A fantasy inventory concept becomes editable Unity uGUI objects. The Inspector shows a potion stack being removed, replaced with crystals, and restored.](docs/elowen/editor.gif)](https://mineant.github.io/mio-game-art/#demo) | [![A reference inventory becomes an editable Unreal Widget Blueprint. The potion stack changes in play.](docs/elowen/unreal.gif)](https://mineant.github.io/mio-game-art/?engine=unreal#demo) |

## What stays editable?

Both demos use the same artwork and measured rectangles. In Unity, select the slot prefab in the Inspector. In Unreal, select the image or count in the Widget Blueprint Designer. Each demo uses project code to change the item while keeping the frame and neighboring gem in place.

| Six potions | Empty slot | Twelve amethysts |
|:---:|:---:|:---:|
| ![Potion with a count of six](docs/elowen/filled.png) | ![Empty frame with no count](docs/elowen/empty.png) | ![Amethyst with a count of twelve](docs/elowen/replaced.png) |

Compare the [original concept](docs/elowen/concept.png), [Unity render](docs/elowen/unity.png) and [Unreal capture](docs/elowen/unreal.png). [Switch engines and test each state](https://mineant.github.io/mio-game-art/?engine=unreal#elowen).

## How the agent builds the scene

1. **Identify the parts.** The agent marks the panel, a sample slot, and the grid spacing. [Layout scripts](ui/decomposition.md) calculate the remaining rectangles in screen pixels.
2. **Separate the artwork.** The [hybrid workflow](ui/hybrid.md) reuses clean assets and crops isolated details. The agent can use ImageGen to redraw obscured layers, such as the empty slot behind an item.
3. **Place the objects.** The [Unity adapter](ui/references/unity.md) maps screen rectangles to RectTransforms. The [Unreal adapter](ui/references/unreal.md) turns the same rectangles into Canvas Panel slots in a new Widget Blueprint.
4. **Wire and verify.** The agent connects interactions with project code, reopens the saved UI and checks the rendered result at different sizes.

## Engine support

| Target | What's available |
|---|---|
| Unity uGUI | Bundled [Editor adapter](ui/references/unity.md), tested on Unity 2022.3.62f3c1. It places existing objects and creates groups and single-sprite Images on an active **Screen Space Overlay** Canvas on the primary display. |
| Unreal UMG | Bundled [editor plugin](ui/references/unreal.md), tested on Unreal 5.9.0 for Windows in two C++ projects. Creates new Widget Blueprints with a canvas that scales to fit. Existing assets stay untouched. |
| Godot and other engines | Artwork and screen rectangles are portable. If the engine exposes suitable tools, your agent can [write and test a native adapter](ui/references/author-adapter.md). These targets need separate verification. |
| Web games | Use the [browser workflow](playbooks/selected-screen-verification.md) in the existing project. |

## Install

For Codex, run this in your project root. For a personal install, use `~/.agents/skills/mio-game-art` as the destination instead.

```sh
git clone https://github.com/Mineant/mio-game-art.git .agents/skills/mio-game-art
```

For Unreal, the agent [installs and builds the included editor plugin](ui/references/unreal.md) with your project's C++ toolchain. No Unreal MCP server is required.

The Unity command-line bridge runs Editor code through a local Funplay MCP connection. [Check the project and port](ui/references/unity.md), back up the scene, and review the placement plan before applying it.

Start a new session and attach an image you have permission to use. Try this prompt in your preferred language.

```text
$mio-game-art Detect this project's UI system. Rebuild the inventory in a new Unity uGUI scene or Unreal UMG Widget Blueprint, whichever matches.
Leave out the background. Show the placement plan before applying it.
Build one slot and test removing, replacing, and restoring its item.
Check the frame and neighboring slots after building the grid.
```

## Requirements

Use an agent that supports [SKILL.md](SKILL.md) and keep the skill folder intact. The guides are in Traditional Chinese. Generation requires ImageGen access through your agent. Bring your own project and assets.

For the Python helpers, use a Python 3.11 virtual environment. Run these commands in the skill folder.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s ui/scripts
python -m unittest discover -s tests
python ui/scripts/concept.py --help
```

Pillow handles image inspection and crop records. OpenCV and NumPy support reference matching. The optional [static HTML comparison](playbooks/static-html.md) also needs `python -m pip install playwright` and `python -m playwright install chromium`.

[Layout tests](https://github.com/Mineant/mio-game-art/actions/workflows/test.yml) cover the offline helpers and distribution. Verify the scene separately in your engine.

## More art workflows

[Art review](playbooks/visual-audit.md) · [Isolated assets](playbooks/isolated-assets.md) · [Character portraits](playbooks/character-portrait.md) · [Narrative CG](playbooks/narrative-cg.md) · [Unity VFX](playbooks/vfx-workflows.md)

[Report a problem](https://github.com/Mineant/mio-game-art/issues) with the target UI system, version, steps, and expected result. Remove private project paths, credentials, and unpublished artwork before posting.
