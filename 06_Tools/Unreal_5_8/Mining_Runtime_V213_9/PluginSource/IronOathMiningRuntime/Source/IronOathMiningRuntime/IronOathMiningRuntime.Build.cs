using UnrealBuildTool;
public class IronOathMiningRuntime : ModuleRules
{
    public IronOathMiningRuntime(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "NetCore" });
    }
}
