using UnrealBuildTool;
public class MioEditor : ModuleRules
{
    public MioEditor(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "Slate", "SlateCore", "UMG", "Json", "UnrealEd", "UMGEditor", "KismetCompiler", "AssetRegistry", "AssetTools", "ImageCore" });
    }
}
