using UnrealBuildTool;

public class IronOathAnimationRuntime : ModuleRules
{
    public IronOathAnimationRuntime(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "PhysicsCore" });
    }
}
