#pragma once

#include "CoreMinimal.h"
#include "IronOathCombatDamageTypes.generated.h"

UENUM(BlueprintType)
enum class EIronOathDamageKind : uint8
{
    Slash,
    Pierce,
    Blunt,
    Chop,
    Mining,
    Fall
};

UENUM(BlueprintType)
enum class EIronOathHitZone : uint8
{
    Unknown,
    Head,
    Torso,
    Arms,
    Legs
};

UENUM(BlueprintType)
enum class EIronOathHitOutcome : uint8
{
    Ignored,
    Parried,
    Blocked,
    GuardBroken,
    ArmorAbsorbed,
    Damaged,
    Killed
};

USTRUCT(BlueprintType)
struct IRONOATHANIMATIONRUNTIME_API FIronOathDamageProfile
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite) EIronOathDamageKind DamageKind = EIronOathDamageKind::Slash;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="0.0")) float BaseDamage = 20.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="0.0")) float PoiseDamage = 15.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="0.0")) float BlockStaminaDamage = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="0.0", ClampMax="1.0")) float ArmorPenetration = 0.10f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="0.0", ClampMax="3.0")) float ReactionStrength = 1.f;
};

USTRUCT(BlueprintType)
struct IRONOATHANIMATIONRUNTIME_API FIronOathArmorZoneRating
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="0.0")) float Armor = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="-1.0", ClampMax="0.90")) float SlashResistance = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="-1.0", ClampMax="0.90")) float PierceResistance = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="-1.0", ClampMax="0.90")) float BluntResistance = 0.f;
};

USTRUCT(BlueprintType)
struct IRONOATHANIMATIONRUNTIME_API FIronOathResolvedHit
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly) EIronOathHitOutcome Outcome = EIronOathHitOutcome::Ignored;
    UPROPERTY(BlueprintReadOnly) EIronOathDamageKind DamageKind = EIronOathDamageKind::Slash;
    UPROPERTY(BlueprintReadOnly) EIronOathHitZone HitZone = EIronOathHitZone::Unknown;
    UPROPERTY(BlueprintReadOnly) float RawDamage = 0.f;
    UPROPERTY(BlueprintReadOnly) float HealthDamage = 0.f;
    UPROPERTY(BlueprintReadOnly) float ArmorPreventedDamage = 0.f;
    UPROPERTY(BlueprintReadOnly) float StaminaDamage = 0.f;
    UPROPERTY(BlueprintReadOnly) float PoiseDamage = 0.f;
    UPROPERTY(BlueprintReadOnly) float HealthAfter = 0.f;
    UPROPERTY(BlueprintReadOnly) float StaminaAfter = 0.f;
    UPROPERTY(BlueprintReadOnly) float PoiseAfter = 0.f;
    UPROPERTY(BlueprintReadOnly) bool bKilled = false;
    UPROPERTY(BlueprintReadOnly) bool bPoiseBroken = false;
    UPROPERTY(BlueprintReadOnly) bool bPoiseJustBroken = false;
    UPROPERTY(BlueprintReadOnly) bool bGuardJustBroken = false;
    UPROPERTY(BlueprintReadOnly) FName HitBone = NAME_None;
};
