using UnrealBuildTool;

public class IronOath : ModuleRules
{
    public IronOath(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

        PublicDependencyModuleNames.AddRange(new string[]
        {
            "Core",
            "CoreUObject",
            "Engine",
            "InputCore",
            "GameplayTasks",
            "NavigationSystem",
            "AIModule"
        });
    }
}
