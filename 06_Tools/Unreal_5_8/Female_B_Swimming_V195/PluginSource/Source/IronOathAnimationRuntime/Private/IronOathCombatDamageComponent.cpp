#include "IronOathCombatDamageComponent.h"
#include "IronOathCombatComboComponent.h"
#include "IronOathHealthDefenseComponent.h"
#include "IronOathHitReactionComponent.h"
#include "GameFramework/Actor.h"

UIronOathCombatDamageComponent::UIronOathCombatDamageComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

void UIronOathCombatDamageComponent::BeginPlay()
{
    Super::BeginPlay();
    if (DamageProfiles.Num() == 0) LoadDefaultV191DamageProfiles();
    if (bAutoBindComboComponent) BindComboIfAvailable();
}

FIronOathDamageProfile UIronOathCombatDamageComponent::MakeProfile(EIronOathDamageKind Kind, float Damage, float Poise, float Guard, float Penetration, float Reaction)
{
    FIronOathDamageProfile P;
    P.DamageKind = Kind;
    P.BaseDamage = Damage;
    P.PoiseDamage = Poise;
    P.BlockStaminaDamage = Guard;
    P.ArmorPenetration = Penetration;
    P.ReactionStrength = Reaction;
    return P;
}

void UIronOathCombatDamageComponent::LoadDefaultV191DamageProfiles()
{
    DamageProfiles.Reset();
    DamageProfiles.Add(EIronOathCombatAction::KnifeLight1, MakeProfile(EIronOathDamageKind::Slash, 18.f, 10.f, 12.f, 0.10f, 0.65f));
    DamageProfiles.Add(EIronOathCombatAction::KnifeLight2, MakeProfile(EIronOathDamageKind::Slash, 20.f, 11.f, 13.f, 0.10f, 0.70f));
    DamageProfiles.Add(EIronOathCombatAction::KnifeHeavy, MakeProfile(EIronOathDamageKind::Pierce, 34.f, 20.f, 24.f, 0.28f, 1.10f));
    DamageProfiles.Add(EIronOathCombatAction::SwordLight1, MakeProfile(EIronOathDamageKind::Slash, 28.f, 22.f, 20.f, 0.12f, 0.90f));
    DamageProfiles.Add(EIronOathCombatAction::SwordLight2, MakeProfile(EIronOathDamageKind::Slash, 30.f, 24.f, 22.f, 0.12f, 0.95f));
    DamageProfiles.Add(EIronOathCombatAction::SwordHeavy, MakeProfile(EIronOathDamageKind::Slash, 50.f, 42.f, 38.f, 0.20f, 1.35f));
    DamageProfiles.Add(EIronOathCombatAction::AxeLight, MakeProfile(EIronOathDamageKind::Chop, 38.f, 36.f, 30.f, 0.15f, 1.15f));
    DamageProfiles.Add(EIronOathCombatAction::AxeHeavy, MakeProfile(EIronOathDamageKind::Chop, 64.f, 66.f, 52.f, 0.25f, 1.60f));
    DamageProfiles.Add(EIronOathCombatAction::AxeChopWood, MakeProfile(EIronOathDamageKind::Chop, 30.f, 30.f, 24.f, 0.18f, 1.15f));
    DamageProfiles.Add(EIronOathCombatAction::PickaxeMine, MakeProfile(EIronOathDamageKind::Mining, 24.f, 58.f, 44.f, 0.38f, 1.30f));
    DamageProfiles.Add(EIronOathCombatAction::PickaxeCombat, MakeProfile(EIronOathDamageKind::Blunt, 42.f, 52.f, 42.f, 0.32f, 1.35f));
    DamageProfiles.Add(EIronOathCombatAction::SpearThrust1, MakeProfile(EIronOathDamageKind::Pierce, 30.f, 22.f, 20.f, 0.32f, 0.90f));
    DamageProfiles.Add(EIronOathCombatAction::SpearThrust2, MakeProfile(EIronOathDamageKind::Pierce, 32.f, 24.f, 22.f, 0.34f, 0.95f));
    DamageProfiles.Add(EIronOathCombatAction::SpearHeavyThrust, MakeProfile(EIronOathDamageKind::Pierce, 54.f, 46.f, 40.f, 0.46f, 1.45f));
    DamageProfiles.Add(EIronOathCombatAction::SpearSweep, MakeProfile(EIronOathDamageKind::Slash, 36.f, 32.f, 28.f, 0.14f, 1.05f));
}

void UIronOathCombatDamageComponent::BindComboIfAvailable()
{
    if (!GetOwner()) return;
    UIronOathCombatComboComponent* Combo = GetOwner()->FindComponentByClass<UIronOathCombatComboComponent>();
    if (!Combo || Combo == BoundCombo) return;
    if (BoundCombo) BoundCombo->OnCombatHitConfirmed.RemoveDynamic(this, &UIronOathCombatDamageComponent::HandleCombatHitConfirmed);
    BoundCombo = Combo;
    BoundCombo->OnCombatHitConfirmed.AddUniqueDynamic(this, &UIronOathCombatDamageComponent::HandleCombatHitConfirmed);
}

bool UIronOathCombatDamageComponent::GetDamageProfile(EIronOathCombatAction Action, FIronOathDamageProfile& OutProfile) const
{
    if (const FIronOathDamageProfile* Found = DamageProfiles.Find(Action))
    {
        OutProfile = *Found;
        return true;
    }
    return false;
}

bool UIronOathCombatDamageComponent::ResolveCombatHit(EIronOathCombatAction Action, AActor* TargetActor, const FHitResult& HitResult)
{
    AActor* Owner = GetOwner();
    if (!Owner || !TargetActor || TargetActor == Owner) return false;
    if (bAuthorityOnly && !Owner->HasAuthority()) return false;

    FIronOathDamageProfile Profile;
    if (!GetDamageProfile(Action, Profile)) return false;

    UIronOathHealthDefenseComponent* TargetHealth = TargetActor->FindComponentByClass<UIronOathHealthDefenseComponent>();
    if (!TargetHealth) return false;

    FVector AttackDirection = (HitResult.ImpactPoint - Owner->GetActorLocation()).GetSafeNormal();
    if (AttackDirection.IsNearlyZero()) AttackDirection = (TargetActor->GetActorLocation() - Owner->GetActorLocation()).GetSafeNormal();

    const FIronOathResolvedHit Result = TargetHealth->ApplyIronOathHit(Profile, Owner, HitResult, AttackDirection);

    if (UIronOathHitReactionComponent* TargetReaction = TargetActor->FindComponentByClass<UIronOathHitReactionComponent>())
    {
        TargetReaction->HandleResolvedCombatHit(Result, Owner, HitResult, AttackDirection, Profile.ReactionStrength);
    }

    if (Result.Outcome == EIronOathHitOutcome::Parried)
    {
        if (UIronOathHitReactionComponent* AttackerReaction = Owner->FindComponentByClass<UIronOathHitReactionComponent>())
        {
            const FVector DefenderDirection = (TargetActor->GetActorLocation() - Owner->GetActorLocation()).GetSafeNormal();
            AttackerReaction->HandleParriedBy(TargetActor, DefenderDirection, FMath::Max(0.75f, Profile.ReactionStrength));
        }
    }

    OnDamageResolved.Broadcast(Action, TargetActor, HitResult, Result);
    return Result.Outcome != EIronOathHitOutcome::Ignored;
}

void UIronOathCombatDamageComponent::HandleCombatHitConfirmed(EIronOathCombatAction Action, AActor* HitActor, const FHitResult& HitResult, float RecommendedHitStopSeconds)
{
    ResolveCombatHit(Action, HitActor, HitResult);
}
