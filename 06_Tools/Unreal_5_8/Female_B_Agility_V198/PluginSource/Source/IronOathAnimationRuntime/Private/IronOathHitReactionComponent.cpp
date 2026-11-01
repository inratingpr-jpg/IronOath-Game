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
#include "Engine/World.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"

UIronOathHitReactionComponent::UIronOathHitReactionComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.bStartWithTickEnabled = false;
    SetIsReplicatedByDefault(true);
}

void UIronOathHitReactionComponent::BeginPlay()
{
    Super::BeginPlay();
    if (bAutoLoadFemaleBV192Montages && LightHitMontages.Num() == 0 && HeavyHitMontages.Num() == 0)
    {
        LoadDefaultFemaleBV192Montages();
    }
    if (GetUpMontages.Num() == 0)
    {
        LoadDefaultFemaleBV193GetUpMontages();
    }
    SetComponentTickEnabled(false);
}

void UIronOathHitReactionComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathHitReactionComponent, CurrentReaction);
    DOREPLIFETIME(UIronOathHitReactionComponent, CurrentDirection);
    DOREPLIFETIME(UIronOathHitReactionComponent, ReactionSerial);
    DOREPLIFETIME(UIronOathHitReactionComponent, bInRagdoll);
    DOREPLIFETIME(UIronOathHitReactionComponent, RagdollPurpose);
    DOREPLIFETIME(UIronOathHitReactionComponent, CurrentGetUpOrientation);
    DOREPLIFETIME(UIronOathHitReactionComponent, bRecoveryInProgress);
    DOREPLIFETIME(UIronOathHitReactionComponent, RecoverySerial);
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


void UIronOathHitReactionComponent::LoadDefaultFemaleBV193GetUpMontages()
{
    const FString Root = TEXT("/Game/IronOath/Characters/Female/Animations/RagdollRecoveryV193/Montages/");
    auto Soft = [&](const TCHAR* Name)
    {
        const FString AssetPath = Root + Name + TEXT(".") + Name;
        return TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(AssetPath));
    };

    GetUpMontages.Add(EIronOathGetUpOrientation::Back,      Soft(TEXT("AM_FemaleB_GetUp_Back_V193")));
    GetUpMontages.Add(EIronOathGetUpOrientation::Front,     Soft(TEXT("AM_FemaleB_GetUp_Front_V193")));
    GetUpMontages.Add(EIronOathGetUpOrientation::LeftSide,  Soft(TEXT("AM_FemaleB_GetUp_Left_V193")));
    GetUpMontages.Add(EIronOathGetUpOrientation::RightSide, Soft(TEXT("AM_FemaleB_GetUp_Right_V193")));
}

void UIronOathHitReactionComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !bInRagdoll || bRecoveryInProgress || RagdollPurpose != EIronOathRagdollPurpose::Knockdown)
    {
        return;
    }

    const float Now = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
    const float Elapsed = FMath::Max(0.f, Now - RagdollStartWorldTime);
    const float MinDown = RequestedMinimumDownTime >= 0.f ? RequestedMinimumDownTime : KnockdownMinRagdollTime;
    if (Elapsed < MinDown)
    {
        return;
    }

    USkeletalMeshComponent* Mesh = ResolveMesh();
    if (!Mesh)
    {
        return;
    }

    const float PelvisSpeed = Mesh->GetPhysicsLinearVelocity(RecoveryPelvisBone).Size();
    if (PelvisSpeed <= RecoverySettleSpeedThreshold)
    {
        SettledAccumulatedTime += DeltaTime;
    }
    else
    {
        SettledAccumulatedTime = 0.f;
    }

    const bool bSettled = SettledAccumulatedTime >= RecoverySettleHoldTime;
    const bool bTimedOut = Elapsed >= RecoveryMaxWait;
    if ((bRecoveryRequested || bAutoRecoverKnockdown) && (bSettled || bTimedOut))
    {
        BeginRecoveryServer();
    }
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

bool UIronOathHitReactionComponent::CanRecoverFromRagdoll() const
{
    const AActor* Owner = GetOwner();
    if (!Owner || !bInRagdoll || bRecoveryInProgress || RagdollPurpose != EIronOathRagdollPurpose::Knockdown)
    {
        return false;
    }
    if (const UIronOathHealthDefenseComponent* HealthDefense = Owner->FindComponentByClass<UIronOathHealthDefenseComponent>())
    {
        if (!HealthDefense->IsAlive())
        {
            return false;
        }
    }
    return CanRagdoll();
}

void UIronOathHitReactionComponent::CaptureTorsoCalibration()
{
    USkeletalMeshComponent* Mesh = ResolveMesh();
    AActor* Owner = GetOwner();
    if (!Mesh || !Owner)
    {
        TorsoNormalCalibrationSign = 1.f;
        return;
    }

    const FVector Pelvis = Mesh->GetBoneLocation(RecoveryPelvisBone);
    const FVector Chest = Mesh->GetBoneLocation(RecoveryChestBone);
    const FVector Left = Mesh->GetBoneLocation(RecoveryLeftShoulderBone);
    const FVector Right = Mesh->GetBoneLocation(RecoveryRightShoulderBone);
    FVector Longitudinal = (Chest - Pelvis).GetSafeNormal();
    FVector Across = (Right - Left).GetSafeNormal();
    FVector Normal = FVector::CrossProduct(Longitudinal, Across).GetSafeNormal();
    if (Normal.IsNearlyZero())
    {
        TorsoNormalCalibrationSign = 1.f;
        return;
    }
    TorsoNormalCalibrationSign = FVector::DotProduct(Normal, Owner->GetActorForwardVector()) >= 0.f ? 1.f : -1.f;
}

EIronOathGetUpOrientation UIronOathHitReactionComponent::DetectGetUpOrientation() const
{
    USkeletalMeshComponent* Mesh = ResolveMesh();
    if (!Mesh)
    {
        return EIronOathGetUpOrientation::Back;
    }

    const FVector Pelvis = Mesh->GetBoneLocation(RecoveryPelvisBone);
    const FVector Chest = Mesh->GetBoneLocation(RecoveryChestBone);
    const FVector Left = Mesh->GetBoneLocation(RecoveryLeftShoulderBone);
    const FVector Right = Mesh->GetBoneLocation(RecoveryRightShoulderBone);

    const FVector Longitudinal = (Chest - Pelvis).GetSafeNormal();
    const FVector Across = (Right - Left).GetSafeNormal();
    FVector TorsoFront = FVector::CrossProduct(Longitudinal, Across).GetSafeNormal() * TorsoNormalCalibrationSign;
    if (TorsoFront.IsNearlyZero())
    {
        return EIronOathGetUpOrientation::Back;
    }

    const float FaceUpDot = FVector::DotProduct(TorsoFront, FVector::UpVector);
    if (FaceUpDot >= 0.45f) return EIronOathGetUpOrientation::Back;
    if (FaceUpDot <= -0.45f) return EIronOathGetUpOrientation::Front;

    const float AcrossUp = FVector::DotProduct(Across, FVector::UpVector);
    return AcrossUp >= 0.f ? EIronOathGetUpOrientation::LeftSide : EIronOathGetUpOrientation::RightSide;
}

bool UIronOathHitReactionComponent::ComputeRecoveryCapsuleLocation(FVector& OutLocation) const
{
    AActor* Owner = GetOwner();
    USkeletalMeshComponent* Mesh = ResolveMesh();
    const ACharacter* Character = Cast<ACharacter>(Owner);
    if (!Owner || !Mesh || !Character || !Character->GetCapsuleComponent() || !GetWorld())
    {
        return false;
    }

    const FVector Pelvis = Mesh->GetBoneLocation(RecoveryPelvisBone);
    const FVector Start = Pelvis + FVector::UpVector * 60.f;
    const FVector End = Pelvis - FVector::UpVector * RecoveryGroundTraceDistance;
    FHitResult GroundHit;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathRecoveryGround), false, Owner);
    if (!GetWorld()->LineTraceSingleByChannel(GroundHit, Start, End, ECC_Visibility, Params))
    {
        return false;
    }

    const float HalfHeight = Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const float Radius = Character->GetCapsuleComponent()->GetScaledCapsuleRadius();
    const FCollisionShape CapsuleShape = FCollisionShape::MakeCapsule(Radius, HalfHeight);

    // Try a few small vertical offsets so recovery does not place the capsule inside a rock/step.
    for (const float ExtraZ : {0.f, 20.f, 40.f})
    {
        const FVector Candidate(Pelvis.X, Pelvis.Y, GroundHit.ImpactPoint.Z + HalfHeight + RecoveryCapsuleExtraClearance + ExtraZ);
        const bool bBlocked = GetWorld()->OverlapBlockingTestByChannel(Candidate, FQuat::Identity, ECC_Pawn, CapsuleShape, Params);
        if (!bBlocked)
        {
            OutLocation = Candidate;
            return true;
        }
    }
    return false;
}

void UIronOathHitReactionComponent::TriggerKnockdown(FVector ImpulseWS, FVector HitLocationWS, FName HitBone, float MinimumDownTime)
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority()) || !bEnableKnockdownRecovery || bInRagdoll || bRecoveryInProgress)
    {
        return;
    }
    if (const UIronOathHealthDefenseComponent* HealthDefense = Owner->FindComponentByClass<UIronOathHealthDefenseComponent>())
    {
        if (!HealthDefense->IsAlive()) return;
    }
    if (!CanRagdoll()) return;

    CaptureTorsoCalibration();
    RagdollPurpose = EIronOathRagdollPurpose::Knockdown;
    RequestedMinimumDownTime = MinimumDownTime;
    RagdollStartWorldTime = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
    SettledAccumulatedTime = 0.f;
    bRecoveryRequested = false;
    bInRagdoll = true;
    CurrentReaction = EIronOathReactionKind::Knockback;
    ++ReactionSerial;
    SetComponentTickEnabled(true);

    const FVector Location = HitLocationWS.IsNearlyZero() ? Owner->GetActorLocation() : HitLocationWS;
    const FName Bone = HitBone.IsNone() ? RagdollRootBone : HitBone;
    MulticastStartRagdoll(ImpulseWS, Location, Bone);
}

void UIronOathHitReactionComponent::RequestRagdollRecovery()
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority()) || !CanRecoverFromRagdoll())
    {
        return;
    }
    bRecoveryRequested = true;
}

UAnimMontage* UIronOathHitReactionComponent::ResolveGetUpMontage(EIronOathGetUpOrientation Orientation) const
{
    if (const TSoftObjectPtr<UAnimMontage>* Soft = GetUpMontages.Find(Orientation))
    {
        return Soft->IsNull() ? nullptr : Soft->LoadSynchronous();
    }
    return nullptr;
}

void UIronOathHitReactionComponent::PlayGetUpLocal(EIronOathGetUpOrientation Orientation)
{
    USkeletalMeshComponent* Mesh = ResolveMesh();
    if (!Mesh) return;
    if (UAnimInstance* Anim = Mesh->GetAnimInstance())
    {
        if (UAnimMontage* Montage = ResolveGetUpMontage(Orientation))
        {
            Anim->Montage_Play(Montage, 1.f);
        }
    }
    OnRecoveryStarted.Broadcast(Orientation);
}

void UIronOathHitReactionComponent::BeginRecoveryServer()
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !CanRecoverFromRagdoll())
    {
        return;
    }

    FVector TargetCapsuleLocation = FVector::ZeroVector;
    if (!ComputeRecoveryCapsuleLocation(TargetCapsuleLocation))
    {
        return; // Never stand up in mid-air.
    }

    CurrentGetUpOrientation = DetectGetUpOrientation();
    bRecoveryRequested = false;
    ++RecoverySerial;
    SetComponentTickEnabled(false);

    // Queue the reliable recovery RPC while the replicated ragdoll flag is still true.
    // The RPC snapshots the physical pose locally before it disables simulation.
    MulticastBeginRecovery(CurrentGetUpOrientation, TargetCapsuleLocation);

    float Duration = RecoveryFallbackDuration;
    if (UAnimMontage* Montage = ResolveGetUpMontage(CurrentGetUpOrientation))
    {
        Duration = FMath::Max(0.1f, Montage->GetPlayLength());
    }
    GetWorld()->GetTimerManager().ClearTimer(RecoveryFinishTimer);
    GetWorld()->GetTimerManager().SetTimer(RecoveryFinishTimer, this, &UIronOathHitReactionComponent::FinishRecoveryServer, Duration, false);
}

void UIronOathHitReactionComponent::FinishRecoveryServer()
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !bRecoveryInProgress)
    {
        return;
    }
    bRecoveryInProgress = false;
    RagdollPurpose = EIronOathRagdollPurpose::None;
    RequestedMinimumDownTime = -1.f;
    SettledAccumulatedTime = 0.f;
    CurrentReaction = EIronOathReactionKind::None;
    ++ReactionSerial;
    MulticastFinishRecovery();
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
        RagdollPurpose = EIronOathRagdollPurpose::Death;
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

    if (bEnableKnockdownRecovery && bAutoKnockdownOnHeavyImpact && EffectiveStrength >= KnockdownReactionThreshold &&
        (Reaction == EIronOathReactionKind::Knockback || Reaction == EIronOathReactionKind::HeavyHit || Reaction == EIronOathReactionKind::GuardBreak || Reaction == EIronOathReactionKind::PoiseBreak))
    {
        FVector KnockDir = AttackDirectionWS.GetSafeNormal();
        if (KnockDir.IsNearlyZero() && DamageCauser)
        {
            KnockDir = (Owner->GetActorLocation() - DamageCauser->GetActorLocation()).GetSafeNormal();
        }
        const FVector KnockImpulse = (KnockDir + FVector(0.f,0.f,0.12f)).GetSafeNormal() * (KnockdownImpulseScale * EffectiveStrength);
        TriggerKnockdown(KnockImpulse, HitResult.ImpactPoint, HitResult.BoneName, KnockdownMinRagdollTime);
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
    RagdollPurpose = EIronOathRagdollPurpose::Death;
    CurrentReaction = EIronOathReactionKind::Death;
    CurrentDirection = ResolveDirection(ImpulseWS);
    ++ReactionSerial;
    MulticastPlayReaction(CurrentReaction, CurrentDirection, 1.f);
    RagdollPurpose = EIronOathRagdollPurpose::Death;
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
    // V194: direct lethal-environment path must be terminal and must never enter recovery.
    bDeathReactionStarted = true;
    bRecoveryRequested = false;
    bRecoveryInProgress = false;
    RagdollPurpose = EIronOathRagdollPurpose::Death;
    CurrentReaction = EIronOathReactionKind::Death;
    ++ReactionSerial;
    PendingRagdollImpulse = ImpulseWS;
    PendingRagdollLocation = HitLocationWS.IsNearlyZero() ? Owner->GetActorLocation() : HitLocationWS;
    PendingRagdollBone = HitBone.IsNone() ? RagdollRootBone : HitBone;
    StartPendingDeathRagdoll();
}

void UIronOathHitReactionComponent::StartPendingDeathRagdoll()
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority())) return;

    if (bInRagdoll)
    {
        RagdollPurpose = EIronOathRagdollPurpose::Death;
        bRecoveryRequested = false;
        bRecoveryInProgress = false;
        SetComponentTickEnabled(false);
        MulticastStartRagdoll(PendingRagdollImpulse, PendingRagdollLocation, PendingRagdollBone);
        return;
    }

    if (!CanRagdoll())
    {
        UE_LOG(LogTemp, Warning, TEXT("IronOath V193: %s has no Physics Asset; death montage remains but ragdoll cannot start."), *GetNameSafe(Owner));
        return;
    }
    CaptureTorsoCalibration();
    RagdollPurpose = EIronOathRagdollPurpose::Death;
    bRecoveryInProgress = false;
    bInRagdoll = true;
    SetComponentTickEnabled(false);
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
            if (UCharacterMovementComponent* Move = Character->GetCharacterMovement())
            {
                if (bRecoveryInProgress) Move->DisableMovement();
                else Move->SetMovementMode(MOVE_Walking);
            }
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

void UIronOathHitReactionComponent::MulticastBeginRecovery_Implementation(EIronOathGetUpOrientation Orientation, FVector_NetQuantize TargetCapsuleLocation)
{
    AActor* Owner = GetOwner();
    USkeletalMeshComponent* Mesh = ResolveMesh();
    if (!Owner || !Mesh) return;

    CurrentGetUpOrientation = Orientation;
    bRecoveryInProgress = true;

    if (UAnimInstance* Anim = Mesh->GetAnimInstance())
    {
        Anim->SavePoseSnapshot(RecoverySnapshotName);
    }

    bInRagdoll = false;
    ApplyRagdollLocal(false, FVector::ZeroVector, FVector::ZeroVector, NAME_None);
    Owner->SetActorLocation(TargetCapsuleLocation, false, nullptr, ETeleportType::TeleportPhysics);

    if (ACharacter* Character = Cast<ACharacter>(Owner))
    {
        if (UCharacterMovementComponent* Move = Character->GetCharacterMovement())
        {
            Move->DisableMovement();
        }
    }

    PlayGetUpLocal(Orientation);
}

void UIronOathHitReactionComponent::MulticastFinishRecovery_Implementation()
{
    bRecoveryInProgress = false;
    RagdollPurpose = EIronOathRagdollPurpose::None;
    if (ACharacter* Character = Cast<ACharacter>(GetOwner()))
    {
        if (UCharacterMovementComponent* Move = Character->GetCharacterMovement())
        {
            Move->SetMovementMode(MOVE_Walking);
        }
    }
    OnRecoveryFinished.Broadcast();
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
    RagdollPurpose = EIronOathRagdollPurpose::None;
    bRecoveryInProgress = false;
    SetComponentTickEnabled(false);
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
    Owner->GetWorldTimerManager().ClearTimer(RecoveryFinishTimer);
    bDeathReactionStarted = false;
    bRecoveryRequested = false;
    bRecoveryInProgress = false;
    RagdollPurpose = EIronOathRagdollPurpose::None;
    RequestedMinimumDownTime = -1.f;
    SettledAccumulatedTime = 0.f;
    SetComponentTickEnabled(false);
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
        // During a live knockdown, wait for MulticastBeginRecovery so each client can
        // SavePoseSnapshot before local physics is disabled.
        if (RagdollPurpose == EIronOathRagdollPurpose::Knockdown && !bRecoveryInProgress)
        {
            return;
        }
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
