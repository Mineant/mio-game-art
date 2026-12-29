# Unreal UMG adapter

The [bundled adapter](../adapters/unreal-umg/adapter.json) creates **new** Widget Blueprints in Unreal 5.9 C++ projects on Windows. It needs Unreal Editor, a compatible C++ build toolchain, and Python 3. The agent can build the included editor plugin. No Unreal MCP server is required.

## Give the agent a starting point

Attach a reference and ask the agent to use the existing project. For example

> $mio-game-art Rebuild the inventory as a new UMG Widget Blueprint. Leave out the world. Build one slot first, reopen the asset and show me the empty and filled states. Preserve existing widgets.

## Set up the editor plugin

Confirm the engine version, project path and clean editor state. Close the target editor before compiling or writing assets from another process. Use a separate project or source-controlled branch. The following commands are for an agent working in the project root. Set the paths for that machine. Use the actual editor target in place of GameEditor.

```powershell
$env:UE_ROOT = 'D:\Epic Games\UE_5.9'
$project = (Resolve-Path .\Game.uproject).Path
$cli = '.agents/skills/mio-game-art/ui/adapters/unreal-umg/adapter.py'
python $cli install $project
& "$env:UE_ROOT\Engine\Build\BatchFiles\Build.bat" GameEditor Win64 Development "-Project=$project" -WaitMutex
python $cli probe $project
```

Install copies the editor-only plugin into Plugins/MioUMG. It refuses to overwrite an existing directory. Check an existing plugin's sources before using it. The plugin loads by default in the tested project. A successful probe prints the engine version and actual project path.

## Prepare the layout

Use the [concept workflow](concept.md) to measure the approved image. Keep positions in original pixels from the upper left, including nested objects. Write SourceArt/plan.json in the project. The agent supplies this file. Here is a minimal input that needs no image assets.

```json
{
  "size": [800, 600],
  "nodes": [
    {"id":"/Bag","parent":"","kind":"group","box":[60,90,300,150]},
    {"id":"/Bag/Border","parent":"/Bag","kind":"image","box":[72,97,120,32],"color":"70461A"},
    {"id":"/Bag/Label","parent":"/Bag","kind":"text","box":[80,100,104,25],"value":"Satchel","size":20,"align":"center"}
  ]
}
```

- List parents first. Only a group can own children. Use short ASCII paths. The adapter turns paths into unique widget names and rejects collisions.
- Each box holds x, y, width and height. The adapter subtracts the parent origin and writes fixed Canvas Panel offsets. A Scale Box fits the whole design to the viewport. The design does not infer responsive rules.
- For PNGs, add a top-level `"sprites":{"Bottle":{"sheet":"Items","rect":[0,0,64,64]}}` and put Items.png in SourceArt. Set `"asset":"Bottle"` on an image node. The rect describes the source pixels, independently of the destination box. Use a six-digit sRGB color. Text size is an approximate reference-pixel height, converted to a default Unreal font size. A progress node needs an asset and a fraction from 0 to 1.
- An optional parentClass such as /Script/MyGame.MyScreen specifies an existing native UserWidget subclass. The project owns input, binding and game logic. Without it the base class is UserWidget.

## Create and verify

```powershell
python $cli plan $project --target WBP_Bag
python $cli apply $project --target WBP_Bag
python $cli inspect $project --target WBP_Bag
python $cli verify $project --target WBP_Bag
```

Review Saved/MioUI/WBP_Bag.json before apply. The source layout, sheets and existing MioUI assets must still match the plan. The commandlet creates /Game/MioUI/WBP_Bag and stores any textures in its sibling WBP_Bag_Art folder. An existing target is only checked. Use a new name for a new revision. Replan after creation before repeating apply.

Inspect and verify reopen the asset in separate editor processes. The readback in Saved/MioUI lists planned nodes, their parents, classes, absolute design rectangles, text and texture references. Verify also exercises a reversible position and size change in memory. Check the rendered widget and its inputs separately in the game. A partial failure can leave new assets on disk. Check logs and source control before retrying. There is no automatic rollback.

## Tested scope

On Unreal 5.9.0 Win64, the Elowen example reused the approved artwork and screen measurements. The agent generated a seven-node sample, then 206 planned widgets plus the three layout containers. The project used scripted Slate clicks in 1672 × 941 and 1280 × 800 viewports. Rendered widget bounds matched the planned rectangles within one pixel. A no-input control showed one step of variation per 8-bit color channel. Above that threshold all changes stayed inside the first slot, and restoring it returned the entire frame to baseline. The [walkthrough](https://mineant.github.io/mio-game-art/?engine=unreal#demo) also shows the icon and text selected separately in Designer.

In a separate C++ project the plugin created and reopened two groups, a solid image and a text label. Two children shared a leaf name under different parents. Reapplying after replanning left the saved asset byte-for-byte unchanged.

Blueprint-only projects, other engine versions, packaging, editing existing assets, arbitrary anchors, Slate and other operating systems remain unverified.
