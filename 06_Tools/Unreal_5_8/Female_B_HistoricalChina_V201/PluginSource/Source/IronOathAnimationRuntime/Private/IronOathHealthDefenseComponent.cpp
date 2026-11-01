#include "IronOathHealthDefenseComponent.h"
#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"

UIronOathHealthDefenseComponent::UIronOathHealthDefenseComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.bStartWithTickEnabled = true;
    SetIsReplicatedByDefault(true);

    ArmorByZone.Add(EIronOathHitZone::Unknown, FIronOathArmorZoneRating());
    ArmorByZone.Add(EIronOathHitZone::Head, FIronOathArmorZoneRating());
    ArmorByZone.Add(EIronOathHitZone::Torso, FIronOathArmorZoneRating());
    ArmorByZone.Add(EIronOathHitZone::Arms, FIronOathArmorZoneRating());
    ArmorByZone.Add(EIronOathHitZone::Legs, FIronOathArmorZoneRating());
}

void UIronOathHealthDefenseComponent::BeginPlay()
{
    Super::BeginPlay();
    if (GetOwner() && GetOwner()->HasAuthority())
    {
        if (bStartAtMaxVitals)
        {
            Health = MaxHealth;
            Stamina = MaxStamina;
            Poise = MaxPoise;
        }
        else
        {
            Health = FMath::Clamp(Health, 0.f, MaxHealth);
            Stamina = FMath::Clamp(Stamina, 0.f, MaxStamina);
            Poise = FMath::Clamp(Poise, 0.f, MaxPoise);
        }
    }
}

void UIronOathHealthDefenseComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, MaxHealth);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, Health);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, MaxStamina);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, Stamina);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, MaxPoise);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, Poise);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, bInvulnerable);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, bDead);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, bBlocking);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, bParryWindowOpen);
    DOREPLIFETIME(UIronOathHealthDefenseComponent, bPoiseBroken);
}

void UIronOathHealthDefenseComponent::OnRep_Health() { OnHealthChanged.Broadcast(Health, MaxHealth); }
void UIronOathHealthDefenseComponent::OnRep_Stamina() { OnStaminaChanged.Broadcast(Stamina, MaxStamina); }
void UIronOathHealthDefenseComponent::OnRep_Poise() { OnPoiseChanged.Broadcast(Poise, MaxPoise); }
void UIronOathHealthDefenseComponent::OnRep_Dead() { if (bDead) OnDeath.Broadcast(nullptr); }
void UIronOathHealthDefenseComponent::OnRep_PoiseBroken() { if (bPoiseBroken) OnPoiseBroken.Broadcast(); }

void UIronOathHealthDefenseComponent::SetHealthInternal(float NewValue)
{
    Health = FMath::Clamp(NewValue, 0.f, FMath::Max(1.f, MaxHealth));
    OnHealthChanged.Broadcast(Health, MaxHealth);
}

void UIronOathHealthDefenseComponent::SetStaminaInternal(float NewValue)
{
    Stamina = FMath::Clamp(NewValue, 0.f, FMath::Max(0.f, MaxStamina));
    OnStaminaChanged.Broadcast(Stamina, MaxStamina);
}

void UIronOathHealthDefenseComponent::SetPoiseInternal(float NewValue)
{
    Poise = FMath::Clamp(NewValue, 0.f, FMath::Max(0.f, MaxPoise));
    OnPoiseChanged.Broadcast(Poise, MaxPoise);
}

EIronOathHitZone UIronOathHealthDefenseComponent::ResolveHitZoneFromBone(FName BoneName) const
{
    const FString B = BoneName.ToString().ToLower();
    if (B.Contains(TEXT("head")) || B.Contains(TEXT("neck"))) return EIronOathHitZone::Head;
    if (B.Contains(TEXT("upperarm")) || B.Contains(TEXT("lowerarm")) || B.Contains(TEXT("hand")) || B.Contains(TEXT("clavicle"))) return EIronOathHitZone::Arms;
    if (B.Contains(TEXT("thigh")) || B.Contains(TEXT("calf")) || B.Contains(TEXT("foot")) || B.Contains(TEXT("ball"))) return EIronOathHitZone::Legs;
    if (B.Contains(TEXT("spine")) || B.Contains(TEXT("pelvis")) || B.Contains(TEXT("root"))) return EIronOathHitZone::Torso;
    return EIronOathHitZone::Unknown;
}

bool UIronOathHealthDefenseComponent::IsAttackInsideArc(const FVector& AttackDirectionWS, float ArcDegrees) const
{
    const AActor* Owner = GetOwner();
    if (!Owner || AttackDirectionWS.IsNearlyZero()) return false;
    const FVector TowardAttacker = (-AttackDirectionWS).GetSafeNormal2D();
    const FVector Forward = Owner->GetActorForwardVector().GetSafeNormal2D();
    if (TowardAttacker.IsNearlyZero() || Forward.IsNearlyZero()) return false;
    const float HalfArcRadians = FMath::DegreesToRadians(FMath::Clamp(ArcDegrees, 1.f, 180.f) * 0.5f);
    return FVector::DotProduct(Forward, TowardAttacker) >= FMath::Cos(HalfArcRadians);
}

float UIronOathHealthDefenseComponent::ResistanceFor(EIronOathDamageKind Kind, const FIronOathArmorZoneRating& Rating) const
{
    switch (Kind)
    {
        case EIronOathDamageKind::Pierce: return Rating.PierceResistance;
        case EIronOathDamageKind::Blunt:
        case EIronOathDamageKind::Mining: return Rating.BluntResistance;
        case EIronOathDamageKind::Fall: return 0.f;
        case EIronOathDamageKind::Slash:
        case EIronOathDamageKind::Chop:
        default: return Rating.SlashResistance;
    }
}

float UIronOathHealthDefenseComponent::ApplyArmor(const FIronOathDamageProfile& Profile, EIronOathHitZone Zone, float InDamage, float& OutPrevented) const
{
    OutPrevented = 0.f;
    const FIronOathArmorZoneRating* Rating = ArmorByZone.Find(Zone);
    if (!Rating) Rating = ArmorByZone.Find(EIronOathHitZone::Unknown);
    if (!Rating) return FMath::Max(0.f, InDamage);

    const float Armor = FMath::Max(0.f, Rating->Armor);
    const float ArmorReduction = (Armor / (Armor + 100.f)) * (1.f - FMath::Clamp(Profile.ArmorPenetration, 0.f, 1.f));
    const float Resist = FMath::Clamp(ResistanceFor(Profile.DamageKind, *Rating), -1.f, 0.90f);
    const float TotalReduction = FMath::Clamp(ArmorReduction + Resist, -1.f, 0.90f);
    const float FinalDamage = FMath::Max(0.f, InDamage * (1.f - TotalReduction));
    OutPrevented = FMath::Max(0.f, InDamage - FinalDamage);
    return FinalDamage;
}

void UIronOathHealthDefenseComponent::TriggerPoiseBreak()
{
    bPoiseBroken = true;
    PoiseBreakRemaining = FMath::Max(0.1f, PoiseBreakDuration);
    OnPoiseBroken.Broadcast();
}

FIronOathResolvedHit UIronOathHealthDefenseComponent::ApplyIronOathHit(const FIronOathDamageProfile& Profile, AActor* DamageCauser, const FHitResult& HitResult, FVector AttackDirectionWS)
{
    FIronOathResolvedHit Result;
    Result.DamageKind = Profile.DamageKind;
    Result.RawDamage = FMath::Max(0.f, Profile.BaseDamage);
    Result.HitBone = HitResult.BoneName;
    Result.HitZone = ResolveHitZoneFromBone(HitResult.BoneName);
    Result.HealthAfter = Health;
    Result.StaminaAfter = Stamina;
    Result.PoiseAfter = Poise;

    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || bDead || bInvulnerable || Result.RawDamage <= 0.f)
    {
        Result.Outcome = EIronOathHitOutcome::Ignored;
        OnHitResolved.Broadcast(Result);
        return Result;
    }

    RegenDelayRemaining = FMath::Max(0.f, RegenDelayAfterHit);

    if (bParryWindowOpen && IsAttackInsideArc(AttackDirectionWS, ParryArcDegrees) && Stamina >= ParryStaminaCost)
    {
        SetStaminaInternal(Stamina - ParryStaminaCost);
        Result.Outcome = EIronOathHitOutcome::Parried;
        Result.StaminaDamage = ParryStaminaCost;
        Result.StaminaAfter = Stamina;
        OnParrySuccess.Broadcast(DamageCauser);
        OnHitResolved.Broadcast(Result);
        return Result;
    }

    float WorkingDamage = Result.RawDamage;
    float PoiseDamage = FMath::Max(0.f, Profile.PoiseDamage);

    if (bBlocking && IsAttackInsideArc(AttackDirectionWS, BlockArcDegrees))
    {
        const float GuardCost = FMath::Max(0.f, Profile.BlockStaminaDamage);
        if (Stamina >= GuardCost)
        {
            SetStaminaInternal(Stamina - GuardCost);
            Result.StaminaDamage = GuardCost;
            WorkingDamage *= FMath::Clamp(BlockHealthLeak, 0.f, 1.f);
            PoiseDamage *= 0.25f;
            Result.Outcome = EIronOathHitOutcome::Blocked;
        }
        else
        {
            Result.StaminaDamage = Stamina;
            SetStaminaInternal(0.f);
            WorkingDamage *= 0.70f;
            Result.Outcome = EIronOathHitOutcome::GuardBroken;
            Result.bGuardJustBroken = true;
            if (!bPoiseBroken) Result.bPoiseJustBroken = true;
            TriggerPoiseBreak();
            OnGuardBroken.Broadcast();
        }
    }

    float ArmorPrevented = 0.f;
    const float FinalDamage = ApplyArmor(Profile, Result.HitZone, WorkingDamage, ArmorPrevented);
    Result.ArmorPreventedDamage = ArmorPrevented;
    Result.HealthDamage = FinalDamage;

    if (PoiseDamage > 0.f && MaxPoise > 0.f)
    {
        SetPoiseInternal(Poise - PoiseDamage);
        Result.PoiseDamage = PoiseDamage;
        if (Poise <= 0.f && !bPoiseBroken)
        {
            Result.bPoiseJustBroken = true;
            TriggerPoiseBreak();
        }
    }

    if (FinalDamage > 0.f)
    {
        SetHealthInternal(Health - FinalDamage);
        if (Result.Outcome != EIronOathHitOutcome::Blocked && Result.Outcome != EIronOathHitOutcome::GuardBroken)
            Result.Outcome = EIronOathHitOutcome::Damaged;
    }
    else if (Result.Outcome == EIronOathHitOutcome::Ignored)
    {
        Result.Outcome = EIronOathHitOutcome::ArmorAbsorbed;
    }

    if (Health <= 0.f)
    {
        bDead = true;
        bBlocking = false;
        bParryWindowOpen = false;
        Result.Outcome = EIronOathHitOutcome::Killed;
        Result.bKilled = true;
        OnDeath.Broadcast(DamageCauser);
    }

    Result.bPoiseBroken = bPoiseBroken;
    Result.HealthAfter = Health;
    Result.StaminaAfter = Stamina;
    Result.PoiseAfter = Poise;
    OnHitResolved.Broadcast(Result);
    return Result;
}


FIronOathResolvedHit UIronOathHealthDefenseComponent::ApplyEnvironmentalDamage(float Damage, EIronOathDamageKind DamageKind, AActor* DamageCauser, FName HitBone, bool bForceKill)
{
    FIronOathResolvedHit Result;
    Result.DamageKind = DamageKind;
    Result.HitBone = HitBone;
    Result.HitZone = ResolveHitZoneFromBone(HitBone);
    Result.HealthAfter = Health;
    Result.StaminaAfter = Stamina;
    Result.PoiseAfter = Poise;

    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || bDead || bInvulnerable)
    {
        Result.Outcome = EIronOathHitOutcome::Ignored;
        OnHitResolved.Broadcast(Result);
        return Result;
    }

    const float RequestedDamage = FMath::Max(0.f, Damage);
    const float AppliedDamage = bForceKill ? Health : FMath::Min(RequestedDamage, Health);
    Result.RawDamage = bForceKill ? FMath::Max(RequestedDamage, Health) : RequestedDamage;
    Result.HealthDamage = AppliedDamage;
    RegenDelayRemaining = FMath::Max(0.f, RegenDelayAfterHit);

    if (AppliedDamage > 0.f || bForceKill)
    {
        SetHealthInternal(bForceKill ? 0.f : Health - AppliedDamage);
        Result.Outcome = EIronOathHitOutcome::Damaged;
    }
    else
    {
        Result.Outcome = EIronOathHitOutcome::Ignored;
    }

    if (Health <= 0.f)
    {
        bDead = true;
        bBlocking = false;
        bParryWindowOpen = false;
        Result.Outcome = EIronOathHitOutcome::Killed;
        Result.bKilled = true;
        OnDeath.Broadcast(DamageCauser);
    }

    Result.bPoiseBroken = bPoiseBroken;
    Result.HealthAfter = Health;
    Result.StaminaAfter = Stamina;
    Result.PoiseAfter = Poise;
    OnHitResolved.Broadcast(Result);
    return Result;
}

void UIronOathHealthDefenseComponent::RequestSetBlocking(bool bNewBlocking)
{
    AActor* Owner = GetOwner();
    if (!Owner) return;
    if (Owner->HasAuthority()) SetBlocking(bNewBlocking);
    else ServerSetBlocking(bNewBlocking);
}

void UIronOathHealthDefenseComponent::ServerSetBlocking_Implementation(bool bNewBlocking)
{
    SetBlocking(bNewBlocking);
}

void UIronOathHealthDefenseComponent::SetBlocking(bool bNewBlocking)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || bDead) return;
    bBlocking = bNewBlocking;
    if (bBlocking) bParryWindowOpen = false;
}

void UIronOathHealthDefenseComponent::SetParryWindowOpen(bool bOpen)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || bDead) return;
    bParryWindowOpen = bOpen;
    if (bOpen) bBlocking = false;
    if (!bOpen) ParryWindowRemaining = 0.f;
}

void UIronOathHealthDefenseComponent::OpenParryWindowForSeconds(float DurationSeconds)
{
    SetParryWindowOpen(true);
    ParryWindowRemaining = FMath::Max(0.01f, DurationSeconds);
}

void UIronOathHealthDefenseComponent::RestoreHealth(float Amount)
{
    if (GetOwner() && GetOwner()->HasAuthority() && !bDead) SetHealthInternal(Health + FMath::Max(0.f, Amount));
}
void UIronOathHealthDefenseComponent::RestoreStamina(float Amount)
{
    if (GetOwner() && GetOwner()->HasAuthority()) SetStaminaInternal(Stamina + FMath::Max(0.f, Amount));
}

bool UIronOathHealthDefenseComponent::ConsumeStamina(float Amount)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || bDead) return false;
    const float Cost = FMath::Max(0.f, Amount);
    if (Stamina + KINDA_SMALL_NUMBER < Cost) return false;
    SetStaminaInternal(Stamina - Cost);
    return true;
}

void UIronOathHealthDefenseComponent::SetStaminaRegenSuppressed(bool bSuppressed)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    bStaminaRegenSuppressed = bSuppressed;
}
void UIronOathHealthDefenseComponent::RestorePoise(float Amount)
{
    if (GetOwner() && GetOwner()->HasAuthority()) SetPoiseInternal(Poise + FMath::Max(0.f, Amount));
}

void UIronOathHealthDefenseComponent::ResetVitals(bool bClearDeath)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    SetHealthInternal(MaxHealth);
    SetStaminaInternal(MaxStamina);
    SetPoiseInternal(MaxPoise);
    bPoiseBroken = false;
    bBlocking = false;
    bParryWindowOpen = false;
    bStaminaRegenSuppressed = false;
    RegenDelayRemaining = ParryWindowRemaining = PoiseBreakRemaining = 0.f;
    if (bClearDeath) bDead = false;
}

void UIronOathHealthDefenseComponent::SetArmorForZone(EIronOathHitZone Zone, const FIronOathArmorZoneRating& Rating)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    ArmorByZone.Add(Zone, Rating);
}

void UIronOathHealthDefenseComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || bDead) return;

    const float Dt = FMath::Max(0.f, DeltaTime);
    RegenDelayRemaining = FMath::Max(0.f, RegenDelayRemaining - Dt);

    if (ParryWindowRemaining > 0.f)
    {
        ParryWindowRemaining = FMath::Max(0.f, ParryWindowRemaining - Dt);
        if (ParryWindowRemaining <= 0.f) bParryWindowOpen = false;
    }

    if (PoiseBreakRemaining > 0.f)
    {
        PoiseBreakRemaining = FMath::Max(0.f, PoiseBreakRemaining - Dt);
        if (PoiseBreakRemaining <= 0.f)
        {
            bPoiseBroken = false;
            if (Poise <= 0.f) SetPoiseInternal(FMath::Min(MaxPoise, MaxPoise * 0.35f));
        }
    }

    if (RegenDelayRemaining <= 0.f)
    {
        if (!bBlocking && !bStaminaRegenSuppressed && MaxStamina > 0.f && Stamina < MaxStamina && StaminaRegenPerSecond > 0.f)
            SetStaminaInternal(Stamina + StaminaRegenPerSecond * Dt);
        if (!bPoiseBroken && MaxPoise > 0.f && Poise < MaxPoise && PoiseRegenPerSecond > 0.f)
            SetPoiseInternal(Poise + PoiseRegenPerSecond * Dt);
    }
}
