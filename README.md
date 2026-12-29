# Mio Game Art

**An AI coding skill that turns a reference image into Unity UI you can edit in the Inspector.**

Your agent can see where a button belongs in a screenshot. Unity needs the button's position relative to its parent, accounting for anchors, pivot, and Canvas scale. Mio Game Art reads the scene and handles that conversion directly in Unity uGUI. You can skip the HTML mockup.

[Watch the Unity demo](https://mineant.github.io/mio-game-art/#demo) · [Install](#install) · [Engine support](#engine-support) · [繁體中文](README.zh-Hant.md)

[![A fantasy inventory concept becomes editable Unity uGUI objects. The Inspector shows a potion stack being removed, replaced with crystals, and restored.](docs/elowen/editor.gif)](https://mineant.github.io/mio-game-art/#demo)

## What stays editable?

In [Elowen's satchel](https://mineant.github.io/mio-game-art/#elowen), each slot uses the same prefab. Remove the potion and its count disappears. The frame stays put. Swap in twelve amethysts and the neighboring gem stays untouched.

| Six potions | Empty slot | Twelve amethysts |
|:---:|:---:|:---:|
| ![Potion with a count of six](docs/elowen/filled.png) | ![Empty frame with no count](docs/elowen/empty.png) | ![Amethyst with a count of twelve](docs/elowen/replaced.png) |

Compare the [original ImageGen concept](docs/elowen/concept.png) with the [Unity render](docs/elowen/unity.png). The character, equipment, and inventory are separate layers. The scenery stays out of the UI.

## How the agent builds the scene

1. **Identify the parts.** The agent marks the panel, a sample slot, and the grid spacing. [Layout scripts](ui/decomposition.md) calculate the remaining rectangles in screen pixels.
2. **Separate the artwork.** The [hybrid workflow](ui/hybrid.md) reuses clean assets and crops isolated details. The agent can use ImageGen to redraw obscured layers, such as the empty slot behind an item.
3. **Place the objects.** The [positioning helper](ui/references/concept.md) maps rectangles to the target screen. The [Unity adapter](ui/references/unity.md) inspects the Canvas, validates the placement plan, and calculates each `RectTransform` in its parent's coordinates.
4. **Wire and verify.** The agent uses project-specific Editor tools for prefabs, text, and interaction. It reopens the scene, checks placement against the reference, and tests item changes in the game.

## Engine support

| Target | What's available |
|---|---|
| Unity uGUI | Bundled [Editor adapter](ui/references/unity.md), tested on Unity 2022.3.62f3c1. It places existing objects and creates groups and single-sprite Images on an active **Screen Space Overlay** Canvas on the primary display. |
| Unreal, Godot, and custom engines | Reuse the layout data and [write a native adapter](ui/references/author-adapter.md). These engines have no bundled adapter. |
| Web games | Use the [browser workflow](playbooks/selected-screen-verification.md) in the existing project. |

## Install

For Codex, run this in your project root. For a personal install, use `~/.agents/skills/mio-game-art` as the destination instead.

```sh
git clone https://github.com/Mineant/mio-game-art.git .agents/skills/mio-game-art
```

The Unity command-line bridge runs Editor code through a local Funplay MCP connection. [Check the project and port](ui/references/unity.md), back up the scene, and review the placement plan before applying it.

Start a new session and attach an image you have permission to use. Try this prompt in your preferred language.

```text
$mio-game-art Rebuild this inventory in a separate Unity uGUI preview scene.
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
