#include "IOMineFaceActor.h"
#include "IOMineSiteActor.h"
#include "IOInventoryComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Net/UnrealNetwork.h"

AIOMineFaceActor::AIOMineFaceActor()
{
    bReplicates = true;
    PrimaryActorTick.bCanEverTick = false;

    Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
    SetRootComponent(Mesh);
    RemainingYieldUnits = InitialYieldUnits;
}

void AIOMineFaceActor::Interact_Implementation(AActor* Interactor)
{
    HarvestOneUnit(Interactor);
}

bool AIOMineFaceActor::HarvestOneUnit(AActor* Harvester)
{
    if (!HasAuthority() || !bActiveFace || RemainingYieldUnits <= 0 || !Harvester) return false;

    UIOInventoryComponent* Inventory = Harvester->FindComponentByClass<UIOInventoryComponent>();
    if (!Inventory) return false;

    static const TMap<EIOOreType, FName> OreIds = {
        {EIOOreType::Copper, TEXT("ore_copper")},
        {EIOOreType::Tin, TEXT("ore_tin")},
        {EIOOreType::Iron, TEXT("ore_iron")},
        {EIOOreType::Silver, TEXT("ore_silver")},
        {EIOOreType::Gold, TEXT("ore_gold")}
    };

    const FName* ItemId = OreIds.Find(OreType);
    if (!ItemId || !Inventory->TryAddItem(*ItemId, 1)) return false;

    --RemainingYieldUnits;
    if (RemainingYieldUnits <= 0) ExhaustFace();
    return true;
}

void AIOMineFaceActor::ActivateFace()
{
    if (!HasAuthority()) return;
    RemainingYieldUnits = FMath::Max(1, InitialYieldUnits);
    bActiveFace = true;
}

void AIOMineFaceActor::ExhaustFace()
{
    if (!HasAuthority()) return;
    RemainingYieldUnits = 0;
    bActiveFace = false;
    if (MineSite) MineSite->NotifyFaceExhausted(this);
}

void AIOMineFaceActor::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AIOMineFaceActor, RemainingYieldUnits);
    DOREPLIFETIME(AIOMineFaceActor, bActiveFace);
}
