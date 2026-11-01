#include "IOProgressionComponent.h"
#include "Net/UnrealNetwork.h"

UIOProgressionComponent::UIOProgressionComponent()
{
    SetIsReplicatedByDefault(true);
    PrimaryComponentTick.bCanEverTick = false;
}

int32 UIOProgressionComponent::GetXPForNextLevel() const
{
    if (Level >= MaxLevel) return 0;
    return 100 + (Level - 1) * 60; // provisional tuning; replace with DataTable later.
}

void UIOProgressionComponent::AddXP(int32 Amount)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || Amount <= 0 || Level >= MaxLevel) return;
    XP += Amount;
    while (Level < MaxLevel)
    {
        const int32 Need = GetXPForNextLevel();
        if (Need <= 0 || XP < Need) break;
        XP -= Need;
        ++Level;
    }
    if (Level >= MaxLevel) XP = 0;
}

void UIOProgressionComponent::RestoreState(int32 InLevel, int32 InXP)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    Level = FMath::Clamp(InLevel, 1, MaxLevel);
    XP = FMath::Max(0, InXP);
}

void UIOProgressionComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIOProgressionComponent, Level);
    DOREPLIFETIME(UIOProgressionComponent, XP);
}
