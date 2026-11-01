using UnrealBuildTool;
using System.Collections.Generic;

public class IronOathTarget : TargetRules
{
    public IronOathTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V7;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("IronOath");
    }
}
