# Godot Control adapter

Use the [included GDScript](../adapters/godot-control/adapter.gd) to build a **new** .tscn scene in a Godot project. Tested with the standard Godot 4.7.1 Windows editor. No extension, server or C++ build is needed. Confirm project identity and use a trusted project. Run the commands from the project root with the matching Godot editor executable on PATH.

## Input

Give your agent an approved reference. Have it [identify the layers](../decomposition.md), measure full-image rectangles and preserve any [crop offsets](concept.md). The agent writes plan.json at the project root. For example, this creates a static slot with a quantity label and needs no external art.

```json
{
  "size": [800, 600],
  "nodes": [
    {"id":"/Bag","parent":"","kind":"group","box":[60,90,300,150]},
    {"id":"/Bag/Well","parent":"/Bag","kind":"image","box":[72,100,80,80],"color":"162421"},
    {"id":"/Bag/Count","parent":"/Bag","kind":"text","box":[118,148,28,26],"size":20,"value":"6","align":"right"}
  ]
}
```

List groups before their children. Use unique paths and valid Godot node names. Each box gives x, y, width and height in source pixels, measured from the top left of the image even for nested children. The script subtracts the parent origin. It builds Control, TextureRect, Label and TextureProgressBar nodes with fixed offsets.

For sprites, add a top-level `"sprites":{"Bottle":{"sheet":"Items","rect":[0,0,64,64]}}` and put Items.png under SourceArt. Use `"asset":"Bottle"` on an image node. Source rectangles become AtlasTexture regions in the saved scene. A progress node needs an asset and a fraction from 0 to 1. Text size is an approximate pixel height. Set hidden to true for an initially empty layer.

## Run

```powershell
$adapter = (Resolve-Path .agents/skills/mio-game-art/ui/adapters/godot-control/adapter.gd).Path
godot --headless --path . --script $adapter -- probe
godot --headless --path . --import
godot --headless --path . --script $adapter -- plan plan.json Bag
godot --headless --path . --script $adapter -- apply plan.json Bag
godot --headless --path . --script $adapter -- inspect plan.json Bag
godot --headless --path . --script $adapter -- verify plan.json Bag
```

Review the preview at the printed user data path. Apply checks the source, sprites, project path and target against the preview. It saves Bag.tscn only when absent. Existing scenes are checked without overwriting. Replan after creation. Use a fresh name for a revision. Verify reopens the scene, reads geometry, text and atlas regions, then moves, resizes and restores a child in memory. Inspect returns the planned nodes and their saved bounds.

Open the scene in 2D and select an individual layer. The project supplies input handlers and scaling. For Elowen we used canvas_items stretch with preserved aspect ratio and the design size as the viewport. Containers, reflow, editing existing scenes and gameplay binding are outside this adapter.

## Evidence

[Elowen in Godot](https://mineant.github.io/mio-game-art/?engine=godot#demo) started with a seven-node sample and expanded to 206 children. The same slot received scripted mouse clicks through the viewport. At 1672 × 941 and 1280 × 720 rendered pixels the empty and replacement states changed only the first slot. Restoring the item reproduced the original frame exactly. A separate project with no Elowen content saved and reopened two children named Flag under different parents. A stale plan was rejected. Replanning and applying again left the scene file unchanged.
