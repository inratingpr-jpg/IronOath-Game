#include "IronOathHitReactionComponent.h"
#include "IronOathHealthDefenseComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Components/CapsuleComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Net/UnrealNetwork.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "TimerManager.h"

UIronOathHitReactionComponent::UIronOathHitReactionComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    SetIsReplicatedByDefault(true);
}

void UIronOathHitReactionComponent::BeginPlay()
{
    Super::BeginPlay();
    if (bAutoLoadFemaleBV192Montages && LightHitMontages.Num() == 0 && HeavyHitMontages.Num() == 0)
    {
        LoadDefaultFemaleBV192Montages();
    }
}

void UIronOathHitReactionComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathHitReactionComponent, CurrentReaction);
    DOREPLIFETIME(UIronOathHitReactionComponent, CurrentDirection);
    DOREPLIFETIME(UIronOathHitReactionComponent, ReactionSerial);
    DOREPLIFETIME(UIronOathHitReactionComponent, bInRagdoll);
}

void UIronOathHitReactionComponent::LoadDefaultFemaleBV192Montages()
{
    const FString Root = TEXT("/Game/IronOath/Characters/Female/Animations/HitReactionsV192/Montages/");
    auto Soft = [&](const TCHAR* Name)
    {
        const FString AssetPath = Root + Name + TEXT(".") + Name;
        return TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(AssetPath));
    };

    LightHitMontages.Add(EIronOathReactionDirection::Front, Soft(TEXT("AM_FemaleB_HitReact_Front_Light_V192")));
    LightHitMontages.Add(EIronOathReactionDirection::Back,  Soft(TEXT("AM_FemaleB_HitReact_Back_Light_V192")));
    LightHitMontages.Add(EIronOathReactionDirection::Left,  Soft(TEXT("AM_FemaleB_HitReact_Left_Light_V192")));
    LightHitMontages.Add(EIronOathReactionDirection::Right, Soft(TEXT("AM_FemaleB_HitReact_Right_Light_V192")));

    HeavyHitMontages.Add(EIronOathReactionDirection::Front, Soft(TEXT("AM_FemaleB_HitReact_Front_Heavy_V192")));
    HeavyHitMontages.Add(EIronOathReactionDirection::Back,  Soft(TEXT("AM_FemaleB_HitReact_Back_Heavy_V192")));
    HeavyHitMontages.Add(EIronOathReactionDirection::Left,  Soft(TEXT("AM_FemaleB_HitReact_Left_Heavy_V192")));
    HeavyHitMontages.Add(EIronOathReactionDirection::Right, Soft(TEXT("AM_FemaleB_HitReact_Right_Heavy_V192")));

    DeathMontages.Add(EIronOathReactionDirection::Front, Soft(TEXT("AM_FemaleB_Death_Front_V192")));
    DeathMontages.Add(EIronOathReactionDirection::Back,  Soft(TEXT("AM_FemaleB_Death_Back_V192")));
    DeathMontages.Add(EIronOathReactionDirection::Left,  Soft(TEXT("AM_FemaleB_Death_Left_V192")));
    DeathMontages.Add(EIronOathReactionDirection::Right, Soft(TEXT("AM_FemaleB_Death_Right_V192")));

    GuardBreakMontage = Soft(TEXT("AM_FemaleB_GuardBreak_V192"));
    PoiseBreakMontage = Soft(TEXT("AM_FemaleB_PoiseBreak_V192"));
    ParriedStaggerMontage = Soft(TEXT("AM_FemaleB_ParriedStagger_V192"));
}

USkeletalMeshComponent* UIronOathHitReactionComponent::ResolveMesh() const
{
    AActor* Owner = GetOwner();
    if (!Owner) return nullptr;
    if (const ACharacter* Character = Cast<ACharacter>(Owner)) return Character->GetMesh();
    return Owner->FindComponentByClass<USkeletalMeshComponent>();
}

bool UIronOathHitReactionComponent::CanRagdoll() const
{
    const USkeletalMeshComponent* Mesh = ResolveMesh();
    return Mesh && Mesh->GetPhysicsAsset() != nullptr;
}

EIronOathReactionDirection UIronOathHitReactionComponent::ResolveDirection(const FVector& AttackDirectionWS) const
{
    const AActor* Owner = GetOwner();
    if (!Owner || AttackDirectionWS.IsNearlyZero()) return EIronOathReactionDirection::Front;

    const FVector TowardAttacker = (-AttackDirectionWS).GetSafeNormal2D();
    const FVector Fwd = Owner->GetActorForwardVector().GetSafeNormal2D();
    const FVector Right = Owner->GetActorRightVector().GetSafeNormal2D();
    const float F = FVector::DotProduct(Fwd, TowardAttacker);
    const float R = FVector::DotProduct(Right, TowardAttacker);

    if (F >= 0.5f) return EIronOathReactionDirection::Front;
    if (F <= -0.5f) return EIronOathReactionDirection::Back;
    return R >= 0.f ? EIronOathReactionDirection::Right : EIronOathReactionDirection::Left;
}

EIronOathReactionKind UIronOathHitReactionComponent::ResolveReactionKind(const FIronOathResolvedHit& Result, float EffectiveStrength) const
{
    if (Result.bKilled || Result.Outcome == EIronOathHitOutcome::Killed) return EIronOathReactionKind::Death;
    if (Result.Outcome == EIronOathHitOutcome::Parried) return EIronOathReactionKind::None;
    if (Result.Outcome == EIronOathHitOutcome::GuardBroken) return EIronOathReactionKind::GuardBreak;
    if (Result.bPoiseJustBroken) return EIronOathReactionKind::PoiseBreak;
    if (Result.Outcome == EIronOathHitOutcome::Blocked) return EIronOathReactionKind::LightHit;
    if (EffectiveStrength >= KnockbackThreshold) return EIronOathReactionKind::Knockback;
    if (EffectiveStrength >= HeavyReactionThreshold) return EIronOathReactionKind::HeavyHit;
    if (Result.Outcome == EIronOathHitOutcome::Damaged || Result.Outcome == EIronOathHitOutcome::ArmorAbsorbed) return EIronOathReactionKind::LightHit;
    return EIronOathReactionKind::None;
}

void UIronOathHitReactionComponent::HandleResolvedCombatHit(const FIronOathResolvedHit& Result, AActor* DamageCauser, const FHitResult& HitResult, FVector AttackDirectionWS, float ReactionStrength)
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority())) return;

    float EffectiveStrength = FMath::Max(0.f, ReactionStrength);
    if (Result.HitZone == EIronOathHitZone::Head) EffectiveStrength += HeadReactionBonus;

    const EIronOathReactionDirection Direction = ResolveDirection(AttackDirectionWS);
    const EIronOathReactionKind Reaction = ResolveReactionKind(Result, EffectiveStrength);
    if (Reaction == EIronOathReactionKind::None) return;

    CurrentReaction = Reaction;
    CurrentDirection = Direction;
    ++ReactionSerial;
    MulticastPlayReaction(Reaction, Direction, EffectiveStrength);

    if (Reaction == EIronOathReactionKind::Death)
    {
        if (bDeathReactionStarted) return;
        bDeathReactionStarted = true;
        PendingRagdollBone = HitResult.BoneName.IsNone() ? RagdollRootBone : HitResult.BoneName;
        PendingRagdollLocation = HitResult.ImpactPoint.IsNearlyZero() ? Owner->GetActorLocation() : HitResult.ImpactPoint;
        FVector ForceDir = AttackDirectionWS.GetSafeNormal();
        if (ForceDir.IsNearlyZero() && DamageCauser) ForceDir = (Owner->GetActorLocation() - DamageCauser->GetActorLocation()).GetSafeNormal();
        PendingRagdollImpulse = (ForceDir + FVector(0,0,0.18f)).GetSafeNormal() * (EffectiveStrength * DeathImpulseScale * 100.f);

        if (bEnableDeathRagdoll)
        {
            if (DeathRagdollDelay <= KINDA_SMALL_NUMBER) StartPendingDeathRagdoll();
            else Owner->GetWorldTimerManager().SetTimer(DeathRagdollTimer, this, &UIronOathHitReactionComponent::StartPendingDeathRagdoll, DeathRagdollDelay, false);
        }
        return;
    }

    if (bEnableKnockback && (Reaction == EIronOathReactionKind::Knockback || Reaction == EIronOathReactionKind::GuardBreak || Reaction == EIronOathReactionKind::PoiseBreak))
    {
        ApplyKnockbackServer(AttackDirectionWS, EffectiveStrength);
    }

    if (bEnablePartialPhysicsHitReact && (Reaction == EIronOathReactionKind::HeavyHit || Reaction == EIronOathReactionKind::Knockback) && !HitResult.BoneName.IsNone())
    {
        const FVector Impulse = AttackDirectionWS.GetSafeNormal() * (EffectiveStrength * 4500.f);
        MulticastPartialPhysicsHit(HitResult.BoneName, Impulse, HitResult.ImpactPoint);
    }
}

void UIronOathHitReactionComponent::HandleParriedBy(AActor* Defender, FVector DefenderDirectionWS, float Strength)
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority())) return;
    CurrentReaction = EIronOathReactionKind::ParriedStagger;
    CurrentDirection = ResolveDirection(-DefenderDirectionWS);
    ++ReactionSerial;
    MulticastPlayReaction(CurrentReaction, CurrentDirection, FMath::Max(0.5f, Strength));
    if (bEnableKnockback) ApplyKnockbackServer(-DefenderDirectionWS, FMath::Clamp(Strength, 0.5f, 1.2f) * 0.65f);
}

void UIronOathHitReactionComponent::TriggerEnvironmentalDeath(FVector ImpulseWS, FVector HitLocationWS, FName HitBone)
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority()) || bDeathReactionStarted) return;
    bDeathReactionStarted = true;
    CurrentReaction = EIronOathReactionKind::Death;
    CurrentDirection = ResolveDirection(ImpulseWS);
    ++ReactionSerial;
    MulticastPlayReaction(CurrentReaction, CurrentDirection, 1.f);
    PendingRagdollImpulse = ImpulseWS;
    PendingRagdollLocation = HitLocationWS.IsNearlyZero() ? Owner->GetActorLocation() : HitLocationWS;
    PendingRagdollBone = HitBone.IsNone() ? RagdollRootBone : HitBone;
    if (bEnableDeathRagdoll)
    {
        if (DeathRagdollDelay <= KINDA_SMALL_NUMBER) StartPendingDeathRagdoll();
        else Owner->GetWorldTimerManager().SetTimer(DeathRagdollTimer, this, &UIronOathHitReactionComponent::StartPendingDeathRagdoll, DeathRagdollDelay, false);
    }
}

void UIronOathHitReactionComponent::ForceDeathRagdoll(FVector ImpulseWS, FVector HitLocationWS, FName HitBone)
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority())) return;
    PendingRagdollImpulse = ImpulseWS;
    PendingRagdollLocation = HitLocationWS.IsNearlyZero() ? Owner->GetActorLocation() : HitLocationWS;
    PendingRagdollBone = HitBone.IsNone() ? RagdollRootBone : HitBone;
    StartPendingDeathRagdoll();
}

void UIronOathHitReactionComponent::StartPendingDeathRagdoll()
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority()) || bInRagdoll) return;
    if (!CanRagdoll())
    {
        UE_LOG(LogTemp, Warning, TEXT("IronOath V192: %s has no Physics Asset; death montage remains but ragdoll cannot start."), *GetNameSafe(Owner));
        return;
    }
    bInRagdoll = true;
    MulticastStartRagdoll(PendingRagdollImpulse, PendingRagdollLocation, PendingRagdollBone);
}

void UIronOathHitReactionComponent::ApplyKnockbackServer(const FVector& AttackDirectionWS, float Strength)
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority()) return;
    FVector Dir = AttackDirectionWS.GetSafeNormal2D();
    if (Dir.IsNearlyZero()) Dir = Owner->GetActorForwardVector();
    const float Horizontal = FMath::Clamp(KnockbackVelocity * FMath::Max(0.25f, Strength), 0.f, MaxKnockbackVelocity);
    const FVector Launch = Dir * Horizontal + FVector::UpVector * FMath::Min(KnockbackUpVelocity * Strength, MaxKnockbackVelocity * 0.4f);

    if (ACharacter* Character = Cast<ACharacter>(Owner))
    {
        Character->LaunchCharacter(Launch, false, false);
    }
    else if (UPrimitiveComponent* RootPrimitive = Cast<UPrimitiveComponent>(Owner->GetRootComponent()))
    {
        if (RootPrimitive->IsSimulatingPhysics()) RootPrimitive->AddImpulse(Launch * RootPrimitive->GetMass());
    }
}

UAnimMontage* UIronOathHitReactionComponent::ResolveMontage(EIronOathReactionKind Reaction, EIronOathReactionDirection Direction) const
{
    const TSoftObjectPtr<UAnimMontage>* Soft = nullptr;
    if (Reaction == EIronOathReactionKind::LightHit) Soft = LightHitMontages.Find(Direction);
    else if (Reaction == EIronOathReactionKind::HeavyHit || Reaction == EIronOathReactionKind::Knockback) Soft = HeavyHitMontages.Find(Direction);
    else if (Reaction == EIronOathReactionKind::Death) Soft = DeathMontages.Find(Direction);
    if (Soft) return Soft->IsNull() ? nullptr : Soft->LoadSynchronous();
    if (Reaction == EIronOathReactionKind::GuardBreak) return GuardBreakMontage.IsNull() ? nullptr : GuardBreakMontage.LoadSynchronous();
    if (Reaction == EIronOathReactionKind::PoiseBreak) return PoiseBreakMontage.IsNull() ? nullptr : PoiseBreakMontage.LoadSynchronous();
    if (Reaction == EIronOathReactionKind::ParriedStagger) return ParriedStaggerMontage.IsNull() ? nullptr : ParriedStaggerMontage.LoadSynchronous();
    return nullptr;
}

void UIronOathHitReactionComponent::PlayReactionLocal(EIronOathReactionKind Reaction, EIronOathReactionDirection Direction, float Strength)
{
    if (bInRagdoll) return;
    if (USkeletalMeshComponent* Mesh = ResolveMesh())
    {
        if (UAnimInstance* Anim = Mesh->GetAnimInstance())
        {
            if (UAnimMontage* Montage = ResolveMontage(Reaction, Direction))
            {
                const float Rate = FMath::Clamp(1.f + (Strength - 1.f) * 0.08f, 0.92f, 1.10f);
                Anim->Montage_Play(Montage, Rate);
            }
        }
    }
    OnReactionStarted.Broadcast(Reaction, Direction, Strength);
}

void UIronOathHitReactionComponent::MulticastPlayReaction_Implementation(EIronOathReactionKind Reaction, EIronOathReactionDirection Direction, float Strength)
{
    PlayReactionLocal(Reaction, Direction, Strength);
}

void UIronOathHitReactionComponent::ApplyRagdollLocal(bool bEnable, const FVector& ImpulseWS, const FVector& HitLocationWS, FName HitBone)
{
    AActor* Owner = GetOwner();
    USkeletalMeshComponent* Mesh = ResolveMesh();
    if (!Owner || !Mesh) return;

    if (bEnable)
    {
        if (!Mesh->GetPhysicsAsset()) return;
        if (!bLocalRagdollApplied)
        {
            SavedMeshCollisionProfile = Mesh->GetCollisionProfileName();
            if (ACharacter* Character = Cast<ACharacter>(Owner))
            {
                if (UCharacterMovementComponent* Move = Character->GetCharacterMovement()) Move->DisableMovement();
                if (UCapsuleComponent* Capsule = Character->GetCapsuleComponent())
                {
                    SavedCapsuleCollision = Capsule->GetCollisionEnabled();
                    Capsule->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                }
            }
            Mesh->SetCollisionProfileName(RagdollCollisionProfile);
            Mesh->SetAllBodiesBelowSimulatePhysics(RagdollRootBone, true, true);
            Mesh->SetAllBodiesBelowPhysicsBlendWeight(RagdollRootBone, 1.f, false, true);
            Mesh->WakeAllRigidBodies();
            bLocalRagdollApplied = true;
        }
        const FName Bone = HitBone.IsNone() ? RagdollRootBone : HitBone;
        if (!ImpulseWS.IsNearlyZero()) Mesh->AddImpulseAtLocation(ImpulseWS, HitLocationWS, Bone);
    }
    else if (bLocalRagdollApplied)
    {
        Mesh->SetAllBodiesBelowPhysicsBlendWeight(RagdollRootBone, 0.f, false, true);
        Mesh->SetAllBodiesBelowSimulatePhysics(RagdollRootBone, false, true);
        if (!SavedMeshCollisionProfile.IsNone()) Mesh->SetCollisionProfileName(SavedMeshCollisionProfile);
        if (ACharacter* Character = Cast<ACharacter>(Owner))
        {
            if (UCapsuleComponent* Capsule = Character->GetCapsuleComponent()) Capsule->SetCollisionEnabled(SavedCapsuleCollision);
            if (UCharacterMovementComponent* Move = Character->GetCharacterMovement()) Move->SetMovementMode(MOVE_Walking);
        }
        bLocalRagdollApplied = false;
    }
    OnRagdollStateChanged.Broadcast(bEnable);
}

void UIronOathHitReactionComponent::MulticastStartRagdoll_Implementation(FVector_NetQuantize ImpulseWS, FVector_NetQuantize HitLocationWS, FName HitBone)
{
    bInRagdoll = true;
    ApplyRagdollLocal(true, ImpulseWS, HitLocationWS, HitBone);
}

void UIronOathHitReactionComponent::MulticastStopRagdoll_Implementation()
{
    bInRagdoll = false;
    ApplyRagdollLocal(false, FVector::ZeroVector, FVector::ZeroVector, NAME_None);
}

void UIronOathHitReactionComponent::StopRagdollForTesting()
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority()) || !bInRagdoll) return;
    if (const UIronOathHealthDefenseComponent* HealthDefense = Owner->FindComponentByClass<UIronOathHealthDefenseComponent>())
    {
        if (!HealthDefense->IsAlive()) return;
    }
    bInRagdoll = false;
    MulticastStopRagdoll();
}

void UIronOathHitReactionComponent::ResetReactionStateAfterRespawn()
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority())) return;
    if (const UIronOathHealthDefenseComponent* HealthDefense = Owner->FindComponentByClass<UIronOathHealthDefenseComponent>())
    {
        if (!HealthDefense->IsAlive()) return;
    }
    Owner->GetWorldTimerManager().ClearTimer(DeathRagdollTimer);
    bDeathReactionStarted = false;
    CurrentReaction = EIronOathReactionKind::None;
    CurrentDirection = EIronOathReactionDirection::Front;
    ++ReactionSerial;
    if (bInRagdoll)
    {
        bInRagdoll = false;
        MulticastStopRagdoll();
    }
}

void UIronOathHitReactionComponent::OnRep_Ragdoll()
{
    if (bInRagdoll)
    {
        const FVector Location = GetOwner() ? GetOwner()->GetActorLocation() : FVector::ZeroVector;
        ApplyRagdollLocal(true, FVector::ZeroVector, Location, RagdollRootBone);
    }
    else
    {
        ApplyRagdollLocal(false, FVector::ZeroVector, FVector::ZeroVector, NAME_None);
    }
}

void UIronOathHitReactionComponent::ApplyPartialPhysicsLocal(FName HitBone, const FVector& ImpulseWS, const FVector& HitLocationWS)
{
    USkeletalMeshComponent* Mesh = ResolveMesh();
    if (!Mesh || !Mesh->GetPhysicsAsset() || HitBone.IsNone()) return;
    Mesh->SetAllBodiesBelowSimulatePhysics(HitBone, true, true);
    Mesh->SetAllBodiesBelowPhysicsBlendWeight(HitBone, PartialPhysicsBlendWeight, false, true);
    Mesh->AddImpulseAtLocation(ImpulseWS, HitLocationWS, HitBone);
    if (UWorld* World = GetWorld())
    {
        World->GetTimerManager().ClearTimer(PartialPhysicsTimer);
        World->GetTimerManager().SetTimer(PartialPhysicsTimer, this, &UIronOathHitReactionComponent::EndPartialPhysicsHit, PartialPhysicsDuration, false);
    }
}

void UIronOathHitReactionComponent::MulticastPartialPhysicsHit_Implementation(FName HitBone, FVector_NetQuantize ImpulseWS, FVector_NetQuantize HitLocationWS)
{
    if (!bInRagdoll) ApplyPartialPhysicsLocal(HitBone, ImpulseWS, HitLocationWS);
}

void UIronOathHitReactionComponent::EndPartialPhysicsHit()
{
    USkeletalMeshComponent* Mesh = ResolveMesh();
    if (!Mesh || bInRagdoll) return;
    Mesh->SetAllBodiesBelowPhysicsBlendWeight(RagdollRootBone, 0.f, false, true);
    Mesh->SetAllBodiesBelowSimulatePhysics(RagdollRootBone, false, true);
}
