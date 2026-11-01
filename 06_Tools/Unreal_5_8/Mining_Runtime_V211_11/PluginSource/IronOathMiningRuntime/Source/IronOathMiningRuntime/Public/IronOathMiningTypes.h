#pragma once
#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "IronOathMiningTypes.generated.h"

UENUM(BlueprintType)
enum class EIronOathOreType : uint8 { Copper, Tin, Iron, Lead, Silver, Gold };
UENUM(BlueprintType)
enum class EIronOathWorkfaceState : uint8 { Available, Claimed, Depleted, WaitingNewFace };

USTRUCT(BlueprintType)
struct FIronOathOreMiningRow : public FTableRowBase
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) EIronOathOreType OreType = EIronOathOreType::Copper;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 RequiredToolTier = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float BaseWorkUnits = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 YieldMin = 1;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 YieldMax = 1;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float RecoveryMinMinutes = 30.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float RecoveryMaxMinutes = 45.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 CharacterXP = 0;
};
