#include "IronOathMineWorkfaceComponent.h"
#include "Net/UnrealNetwork.h"

UIronOathMineWorkfaceComponent::UIronOathMineWorkfaceComponent()
{
    SetIsReplicatedByDefault(true);
}

void UIronOathMineWorkfaceComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathMineWorkfaceComponent, OreType);
    DOREPLIFETIME(UIronOathMineWorkfaceComponent, State);
    DOREPLIFETIME(UIronOathMineWorkfaceComponent, RemainingWorkUnits);
}

bool UIronOathMineWorkfaceComponent::ServerApplyMiningHit(int32 ToolTier, float ToolEfficiency, AActor* Miner)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || State != EIronOathWorkfaceState::Available || ToolTier < RequiredToolTier || ToolEfficiency <= 0.f)
    {
        return false;
    }
    RemainingWorkUnits = FMath::Max(0.f, RemainingWorkUnits - (ToolEfficiency * 10.f));
    if (RemainingWorkUnits <= KINDA_SMALL_NUMBER)
    {
        Deplete(Miner);
    }
    return true;
}

void UIronOathMineWorkfaceComponent::Deplete(AActor* Miner)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    State = EIronOathWorkfaceState::Depleted;
    const int32 Chunks = FMath::RandRange(FMath::Max(0, YieldMin), FMath::Max(YieldMin, YieldMax));
    OnOreGranted.Broadcast(OreType, Chunks);
    // MineController owns persistence and recovery timing. The depleted rock face does not regrow.
}

void UIronOathMineWorkfaceComponent::ServerExposeNewFace()
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    State = EIronOathWorkfaceState::Available;
    // Controller assigns the configured BaseWorkUnits for the newly exposed designated face.
}
