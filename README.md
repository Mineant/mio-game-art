<p align="center"><img src="docs/flask.svg" width="96" alt=""></p>

# Mio Game Art

[![Layout tests](https://github.com/Mineant/mio-game-art/actions/workflows/test.yml/badge.svg)](https://github.com/Mineant/mio-game-art/actions/workflows/test.yml)

**An agent skill for game art direction and editable UI.** Give your coding agent a screenshot and a target project. It can review the art in context, identify reusable components and help rebuild a screen using the project's own UI system.

[Try the interactive demo](https://mineant.github.io/mio-game-art/) · [繁體中文](README.zh-Hant.md) · [Skill instructions](SKILL.md)

## Elowen’s satchel · Unity case study

| Original ImageGen concept | Editable Unity uGUI recreation |
|:---:|:---:|
| [![Original fantasy inventory](docs/elowen/concept.png)](docs/elowen/concept.png) | [![Rebuilt Unity inventory](docs/elowen/unity.png)](docs/elowen/unity.png) |

[Switch between the Unity captures](https://mineant.github.io/mio-game-art/#elowen) to see six potions removed and replaced with twelve amethysts. The agent used the [hybrid workflow](ui/hybrid.md) to build a shared slot prefab. The character, equipment and item art are separate from the backplate. The game world is omitted.

| Filled | Removed | Replaced |
|:---:|:---:|:---:|
| ![Six potions](docs/elowen/filled.png) | ![First slot empty](docs/elowen/empty.png) | ![Twelve amethysts](docs/elowen/replaced.png) |

## Start with one slot

A potion, its quantity and a gold rim can look like one image. Remove the potion and the empty slot should still work. Mio Game Art uses that change of state to decide which layers need to be separate.

| Filled | Empty | Replaced |
|:---:|:---:|:---:|
| <img src="docs/flask.svg" width="76" alt="Rose tonic"> | No icon or count | <img src="docs/shard.svg" width="76" alt="Sea glass"> |
| 6 · gold rim | Same slot | 12 · jade rim |

The demo illustrates state changes in a browser. The skill works inside your agent and uses your project’s tools. You can also request a read-only art review, sprite cleanup, character studies, narrative illustrations, motion feedback or VFX direction.

## Install

For a project using Codex, run this from the project root.

```sh
git clone https://github.com/Mineant/mio-game-art.git .agents/skills/mio-game-art
```

For a personal install, clone into `~/.agents/skills/mio-game-art` instead. Choose one location. If the directory already exists, check your local changes before updating. Other clients that support `SKILL.md` can use their own skill directories. Keep the entire folder together.

Start a new session and attach a reference you have permission to use. The playbooks are written in Traditional Chinese. Ask in your preferred language.

```text
$mio-game-art Rebuild the inventory in this screenshot in my existing game.
Keep the world out of the UI. Show one slot filled, emptied and restored
before building the grid. Work in a separate preview scene.
```

For a review only, try this.

```text
$mio-game-art Review this HUD at gameplay size. Identify the first thing
that draws attention and the smallest change that would help. Do not edit files.
```

## How it works

1. **Measure.** The agent identifies components and records source rectangles. The [decomposition helper](ui/decomposition.md) expands repeated grids and nested positions.
2. **Separate.** Reuse clean artwork. Crop only isolated elements. Use ImageGen for missing or contaminated layers when available. Keep values, focus and input in native controls.
3. **Place.** Use the project's layout tools. The [positioning helper](ui/references/concept.md) can suggest image matches for review or create a plan from known rectangles.
4. **Verify.** Check the result at actual display size, change the state, inspect nearby instances and reload. [Hybrid workflow](ui/hybrid.md)

## Platform support

| Target | What's included |
|---|---|
| Unity uGUI | [Editor adapter](ui/references/unity.md) for active primary-display Screen Space Overlay canvases. Tested on Unity 2022.3.62f3c1. Supports rectangle placement and creation of groups and single-sprite Images. |
| Web | [Browser workflow](playbooks/selected-screen-verification.md) for the existing project. Optional static HTML comparison helper. |
| Unreal, Godot and custom engines | [Platform guide](playbooks/platform.md), portable screen rectangles and [adapter authoring guide](ui/references/author-adapter.md). No bundled engine adapter for these targets. |

The Unity command-line bridge needs a running local Funplay MCP editor connection. Check the project and port before invoking it. The bridge executes editor code. Review plans and back up the relevant scene before applying changes. There is no requirement to build an intermediate HTML page.

## Requirements

Reading the guides only requires a compatible agent. Image generation requires access to ImageGen through your agent. No model, game assets or engine binaries are bundled.

For the Python helpers, use Python 3.11 in a virtual environment. Run these commands in the skill folder.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s ui/scripts
python -m unittest discover -s tests
python ui/scripts/concept.py --help
```

Pillow handles image inspection and crop records. OpenCV and NumPy are needed for reference matching. The optional [static HTML comparison](playbooks/static-html.md) also needs `python -m pip install playwright` and `python -m playwright install chromium`. The Python tests cover offline helpers and distribution integrity. Engine verification runs separately.

## More workflows

[Art review](playbooks/visual-audit.md) · [Isolated assets](playbooks/isolated-assets.md) · [Character portraits](playbooks/character-portrait.md) · [Narrative CG](playbooks/narrative-cg.md) · [Unity VFX](playbooks/vfx-workflows.md)

[Report a problem](https://github.com/Mineant/mio-game-art/issues) with the target UI system, version, steps and expected result. Remove private project paths, credentials and unpublished artwork before posting.
