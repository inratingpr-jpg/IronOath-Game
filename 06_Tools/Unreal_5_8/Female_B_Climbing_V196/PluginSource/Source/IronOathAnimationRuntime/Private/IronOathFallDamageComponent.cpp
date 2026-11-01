#include "IronOathFallDamageComponent.h"
#include "IronOathHealthDefenseComponent.h"
#include "IronOathHitReactionComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Net/UnrealNetwork.h"
#include "Engine/World.h"
#include "TimerManager.h"

UIronOathFallDamageComponent::UIronOathFallDamageComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    SetIsReplicatedByDefault(true);
}

void UIronOathFallDamageComponent::BeginPlay()
{
    Super::BeginPlay();
    CharacterOwner = Cast<ACharacter>(GetOwner());
    if (CharacterOwner)
    {
        CharacterOwner->LandedDelegate.AddUniqueDynamic(this, &UIronOathFallDamageComponent::HandleCharacterLanded);
    }
    if (bAutoLoadFemaleBV194Montages) LoadDefaultFemaleBV194Montages();
}

void UIronOathFallDamageComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (CharacterOwner)
    {
        CharacterOwner->LandedDelegate.RemoveDynamic(this, &UIronOathFallDamageComponent::HandleCharacterLanded);
    }
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(LandingReactionTimer);
    Super::EndPlay(EndPlayReason);
}

void UIronOathFallDamageComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathFallDamageComponent, LastFallOutcome);
    DOREPLIFETIME(UIronOathFallDamageComponent, LastImpactSpeed);
    DOREPLIFETIME(UIronOathFallDamageComponent, LastFallDistance);
    DOREPLIFETIME(UIronOathFallDamageComponent, LastFallDamage);
    DOREPLIFETIME(UIronOathFallDamageComponent, bLandingReactionActive);
    DOREPLIFETIME(UIronOathFallDamageComponent, bLandingRollActive);
}

void UIronOathFallDamageComponent::LoadDefaultFemaleBV194Montages()
{
    HardLandingMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/FallImpactV194/Montages/AM_FemaleB_LandingHard_V194.AM_FemaleB_LandingHard_V194")));
    LandingRollMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/FallImpactV194/Montages/AM_FemaleB_LandingRoll_Fwd_V194.AM_FemaleB_LandingRoll_Fwd_V194")));
}

void UIronOathFallDamageComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CharacterOwner) return;
    UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    if (!Move) return;

    const bool bFalling = Move->IsFalling();
    if (bFalling)
    {
        if (!bWasFalling)
        {
            HighestAirborneZ = CharacterOwner->GetActorLocation().Z;
            PeakDownwardSpeed = FMath::Max(0.f, -CharacterOwner->GetVelocity().Z);
        }
        else
        {
            HighestAirborneZ = FMath::Max(HighestAirborneZ, CharacterOwner->GetActorLocation().Z);
            PeakDownwardSpeed = FMath::Max(PeakDownwardSpeed, FMath::Max(0.f, -CharacterOwner->GetVelocity().Z));
        }
    }
    bWasFalling = bFalling;
}

float UIronOathFallDamageComponent::ComputeFallDamage(float ImpactSpeedCmS) const
{
    if (!bEnableFallDamage || ImpactSpeedCmS <= DamageStartSpeed) return 0.f;
    const float Span = FMath::Max(1.f, LethalFallSpeed - DamageStartSpeed);
    const float Alpha = FMath::Clamp((ImpactSpeedCmS - DamageStartSpeed) / Span, 0.f, 1.f);
    return MaxNonLethalFallDamage * FMath::Pow(Alpha, FMath::Max(0.1f, DamageExponent));
}

EIronOathFallOutcome UIronOathFallDamageComponent::ClassifyFall(float ImpactSpeedCmS, float FallDistanceCm, float HorizontalSpeedCmS, bool bCrouched) const
{
    if (ImpactSpeedCmS >= LethalFallSpeed && FallDistanceCm >= LethalFallDistance) return EIronOathFallOutcome::Lethal;
    if (ImpactSpeedCmS >= KnockdownSpeed) return EIronOathFallOutcome::Knockdown;
    const bool bCanRoll = bAllowLandingRoll && !bCrouched && ImpactSpeedCmS >= RollMinSpeed && ImpactSpeedCmS <= RollMaxSpeed && HorizontalSpeedCmS >= RollMinHorizontalSpeed;
    if (bCanRoll) return EIronOathFallOutcome::LandingRoll;
    if (ImpactSpeedCmS >= HardLandingSpeed) return EIronOathFallOutcome::HardLanding;
    return EIronOathFallOutcome::Safe;
}

void UIronOathFallDamageComponent::HandleCharacterLanded(const FHitResult& Hit)
{
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CharacterOwner) return;

    // UE5.8 ACharacter::Landed/LandedDelegate still exposes the impact-time velocity.
    const FVector LandingVelocity = CharacterOwner->GetVelocity();
    const float ImpactSpeed = FMath::Max(PeakDownwardSpeed, FMath::Max(0.f, -LandingVelocity.Z));
    const float FallDistance = FMath::Max(0.f, HighestAirborneZ - CharacterOwner->GetActorLocation().Z);
    const float HorizontalSpeed = FVector(LandingVelocity.X, LandingVelocity.Y, 0.f).Size();

    bWasFalling = false;
    PeakDownwardSpeed = 0.f;
    HighestAirborneZ = CharacterOwner->GetActorLocation().Z;

    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority())) return;
    ResolveLandingServer(Hit, ImpactSpeed, FallDistance, HorizontalSpeed, LandingVelocity);
}

FVector UIronOathFallDamageComponent::MakeRagdollImpulse(const FVector& LandingVelocity, float ImpactSpeedCmS, bool bLethal) const
{
    FVector Horizontal(LandingVelocity.X, LandingVelocity.Y, 0.f);
    FVector Dir = Horizontal.GetSafeNormal();
    if (Dir.IsNearlyZero() && CharacterOwner) Dir = CharacterOwner->GetActorForwardVector();
    const float H = FMath::Clamp(Horizontal.Size() * (bLethal ? 8.f : 5.f), 900.f, bLethal ? 6500.f : 4200.f);
    const float Z = bLethal ? -FMath::Clamp(ImpactSpeedCmS * 2.2f, 3500.f, 9000.f) : FMath::Clamp(ImpactSpeedCmS * 0.55f, 700.f, 1800.f);
    return Dir * H + FVector(0.f, 0.f, Z);
}

void UIronOathFallDamageComponent::ResolveLandingServer(const FHitResult& Hit, float ImpactSpeedCmS, float FallDistanceCm, float HorizontalSpeedCmS, const FVector& LandingVelocity)
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority()) return;

    UIronOathHealthDefenseComponent* Health = Owner->FindComponentByClass<UIronOathHealthDefenseComponent>();
    UIronOathHitReactionComponent* Reaction = Owner->FindComponentByClass<UIronOathHitReactionComponent>();
    if (Health && !Health->IsAlive()) return;
    if (Health && Health->bInvulnerable)
    {
        LastFallOutcome = EIronOathFallOutcome::Safe;
        LastImpactSpeed = ImpactSpeedCmS;
        LastFallDistance = FallDistanceCm;
        LastFallDamage = 0.f;
        bLandingReactionActive = false;
        bLandingRollActive = false;
        OnFallResolved.Broadcast(LastFallOutcome, LastImpactSpeed, LastFallDistance, LastFallDamage);
        return;
    }

    const bool bCrouched = CharacterOwner ? CharacterOwner->bIsCrouched : false;
    EIronOathFallOutcome Outcome = ClassifyFall(ImpactSpeedCmS, FallDistanceCm, HorizontalSpeedCmS, bCrouched);
    float Damage = ComputeFallDamage(ImpactSpeedCmS);
    if (Outcome == EIronOathFallOutcome::LandingRoll) Damage *= LandingRollDamageMultiplier;

    LastFallOutcome = Outcome;
    LastImpactSpeed = ImpactSpeedCmS;
    LastFallDistance = FallDistanceCm;
    LastFallDamage = 0.f;
    bLandingReactionActive = Outcome == EIronOathFallOutcome::HardLanding || Outcome == EIronOathFallOutcome::LandingRoll;
    bLandingRollActive = Outcome == EIronOathFallOutcome::LandingRoll;

    const FName ImpactBone = TEXT("pelvis");
    FIronOathResolvedHit DamageResult;
    if (Health)
    {
        if (Outcome == EIronOathFallOutcome::Lethal)
        {
            DamageResult = Health->ApplyEnvironmentalDamage(FMath::Max(Damage, Health->Health), EIronOathDamageKind::Fall, Owner, ImpactBone, true);
        }
        else if (Damage > 0.f)
        {
            DamageResult = Health->ApplyEnvironmentalDamage(Damage, EIronOathDamageKind::Fall, Owner, ImpactBone, false);
        }
        LastFallDamage = DamageResult.HealthDamage;
    }

    const FVector ImpactPoint = Hit.ImpactPoint.IsNearlyZero() ? Owner->GetActorLocation() : Hit.ImpactPoint;
    const bool bKilledByDamage = Health && !Health->IsAlive();
    if (Outcome == EIronOathFallOutcome::Lethal || bKilledByDamage)
    {
        LastFallOutcome = EIronOathFallOutcome::Lethal;
        bLandingReactionActive = false;
        bLandingRollActive = false;
        if (Reaction) Reaction->ForceDeathRagdoll(MakeRagdollImpulse(LandingVelocity, ImpactSpeedCmS, true), ImpactPoint, ImpactBone);
    }
    else if (Outcome == EIronOathFallOutcome::Knockdown)
    {
        if (Reaction) Reaction->TriggerKnockdown(MakeRagdollImpulse(LandingVelocity, ImpactSpeedCmS, false), ImpactPoint, ImpactBone, KnockdownMinTime);
    }
    else if (Outcome == EIronOathFallOutcome::HardLanding || Outcome == EIronOathFallOutcome::LandingRoll)
    {
        MulticastPlayLandingReaction(Outcome);
        const float Hold = Outcome == EIronOathFallOutcome::LandingRoll ? 1.05f : 0.62f;
        if (GetWorld()) GetWorld()->GetTimerManager().SetTimer(LandingReactionTimer, this, &UIronOathFallDamageComponent::ClearLandingReactionServer, Hold, false);
    }

    OnFallResolved.Broadcast(LastFallOutcome, LastImpactSpeed, LastFallDistance, LastFallDamage);
}

void UIronOathFallDamageComponent::MulticastPlayLandingReaction_Implementation(EIronOathFallOutcome Outcome)
{
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CharacterOwner || !CharacterOwner->GetMesh()) return;
    UAnimInstance* Anim = CharacterOwner->GetMesh()->GetAnimInstance();
    if (!Anim) return;
    UAnimMontage* Montage = nullptr;
    if (Outcome == EIronOathFallOutcome::LandingRoll && !LandingRollMontage.IsNull()) Montage = LandingRollMontage.LoadSynchronous();
    else if (Outcome == EIronOathFallOutcome::HardLanding && !HardLandingMontage.IsNull()) Montage = HardLandingMontage.LoadSynchronous();
    if (Montage) Anim->Montage_Play(Montage, 1.f);
}

void UIronOathFallDamageComponent::ClearLandingReactionServer()
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    bLandingReactionActive = false;
    bLandingRollActive = false;
}

void UIronOathFallDamageComponent::ResetFallState()
{
    AActor* Owner = GetOwner();
    if (!Owner || (bAuthorityOnly && !Owner->HasAuthority())) return;
    LastFallOutcome = EIronOathFallOutcome::Safe;
    LastImpactSpeed = LastFallDistance = LastFallDamage = 0.f;
    bLandingReactionActive = bLandingRollActive = false;
    PeakDownwardSpeed = 0.f;
    HighestAirborneZ = Owner->GetActorLocation().Z;
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(LandingReactionTimer);
}
