#include "IronOathAgilityComponent.h"
#include "IronOathClimbingComponent.h"
#include "IronOathCombatComboComponent.h"
#include "IronOathFallDamageComponent.h"
#include "IronOathHealthDefenseComponent.h"
#include "IronOathHitReactionComponent.h"
#include "IronOathLedgeComponent.h"
#include "IronOathSwimmingComponent.h"
#include "IronOathTraversalComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Net/UnrealNetwork.h"

UIronOathAgilityComponent::UIronOathAgilityComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    SetIsReplicatedByDefault(true);
}

void UIronOathAgilityComponent::BeginPlay()
{
    Super::BeginPlay();
    CharacterOwner = Cast<ACharacter>(GetOwner());
    if (bAutoLoadFemaleBV198Montages) LoadDefaultFemaleBV198Montages();
}

void UIronOathAgilityComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (GetOwner() && GetOwner()->HasAuthority() && bAgilityActive) FinishActionServer(false);
    Super::EndPlay(EndPlayReason);
}

void UIronOathAgilityComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathAgilityComponent, bAgilityActive);
    DOREPLIFETIME(UIronOathAgilityComponent, CurrentAction);
    DOREPLIFETIME(UIronOathAgilityComponent, CurrentState);
    DOREPLIFETIME(UIronOathAgilityComponent, AgilityProgress01);
    DOREPLIFETIME(UIronOathAgilityComponent, CurrentActionSpeed);
}

void UIronOathAgilityComponent::LoadDefaultFemaleBV198Montages()
{
    SlideMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/AgilityV198/Montages/AM_FemaleB_Agility_Slide_V198.AM_FemaleB_Agility_Slide_V198")));
    DiveRollMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/AgilityV198/Montages/AM_FemaleB_Agility_DiveRoll_V198.AM_FemaleB_Agility_DiveRoll_V198")));
}

bool UIronOathAgilityComponent::CanStartAgility(bool bForDiveRoll) const
{
    if (bHistoricalChinaV201) return false;
    if (!CharacterOwner || bAgilityActive) return false;
    const UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    if (!Move || !Move->IsMovingOnGround()) return false;
    if (const UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) if (!H->IsAlive()) return false;
    if (const UIronOathHitReactionComponent* R = CharacterOwner->FindComponentByClass<UIronOathHitReactionComponent>()) if (R->bInRagdoll || R->bRecoveryInProgress) return false;
    if (const UIronOathTraversalComponent* T = CharacterOwner->FindComponentByClass<UIronOathTraversalComponent>()) if (T->bIsTraversing) return false;
    if (const UIronOathLedgeComponent* L = CharacterOwner->FindComponentByClass<UIronOathLedgeComponent>()) if (L->bLedgeActive) return false;
    if (const UIronOathClimbingComponent* C = CharacterOwner->FindComponentByClass<UIronOathClimbingComponent>()) if (C->bIsClimbing) return false;
    if (const UIronOathSwimmingComponent* S = CharacterOwner->FindComponentByClass<UIronOathSwimmingComponent>()) if (S->bIsSwimming) return false;
    if (const UIronOathFallDamageComponent* F = CharacterOwner->FindComponentByClass<UIronOathFallDamageComponent>()) if (F->bLandingReactionActive) return false;
    const float Speed = FVector(Move->Velocity.X, Move->Velocity.Y, 0.f).Size();
    if (bForDiveRoll) return Speed >= DiveRollMinStartSpeed && DiveRollCooldownRemaining <= 0.f;
    return Speed >= SlideMinStartSpeed;
}

void UIronOathAgilityComponent::CacheMovement()
{
    if (bMovementCached || !CharacterOwner) return;
    if (UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement())
    {
        PreviousGroundFriction = Move->GroundFriction;
        PreviousBrakingWalking = Move->BrakingDecelerationWalking;
        PreviousMaxWalkSpeed = Move->MaxWalkSpeed;
        PreviousMaxWalkSpeedCrouched = Move->MaxWalkSpeedCrouched;
        bMovementCached = true;
    }
}

void UIronOathAgilityComponent::ApplyLowProfileMovement()
{
    if (!CharacterOwner) return;
    UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    if (!Move) return;
    Move->GroundFriction = SlideGroundFriction;
    Move->BrakingDecelerationWalking = SlideBraking;
    Move->MaxWalkSpeed = FMath::Max(PreviousMaxWalkSpeed, SlideMaxSpeed);
    Move->MaxWalkSpeedCrouched = FMath::Max(PreviousMaxWalkSpeedCrouched, SlideMaxSpeed);
    if (!CharacterOwner->bIsCrouched) CharacterOwner->Crouch();
}

void UIronOathAgilityComponent::RestoreMovement()
{
    if (!CharacterOwner || !bMovementCached) return;
    if (UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement())
    {
        Move->GroundFriction = PreviousGroundFriction;
        Move->BrakingDecelerationWalking = PreviousBrakingWalking;
        Move->MaxWalkSpeed = PreviousMaxWalkSpeed;
        Move->MaxWalkSpeedCrouched = PreviousMaxWalkSpeedCrouched;
    }
    if (!bWasCrouchedBeforeAction) CharacterOwner->UnCrouch();
    bMovementCached = false;
}

bool UIronOathAgilityComponent::StartActionServer(EIronOathAgilityAction Action)
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !CharacterOwner) return false;
    const bool bDive = Action == EIronOathAgilityAction::DiveRoll;
    if (!CanStartAgility(bDive)) return false;

    if (bCancelCombatOnAgility)
    {
        if (UIronOathCombatComboComponent* Combat = CharacterOwner->FindComponentByClass<UIronOathCombatComboComponent>()) Combat->CancelCombat(true);
    }
    if (UIronOathFallDamageComponent* Fall = CharacterOwner->FindComponentByClass<UIronOathFallDamageComponent>()) Fall->ResetFallState();

    UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    FVector GroundVelocity(Move->Velocity.X, Move->Velocity.Y, 0.f);
    ActionDirection = GroundVelocity.GetSafeNormal();
    if (ActionDirection.IsNearlyZero()) ActionDirection = CharacterOwner->GetActorForwardVector().GetSafeNormal2D();

    CacheMovement();
    bWasCrouchedBeforeAction = CharacterOwner->bIsCrouched;
    ApplyLowProfileMovement();

    bAgilityActive = true;
    CurrentAction = Action;
    CurrentState = EIronOathAgilityState::Active;
    AgilityProgress01 = 0.f;
    ActionElapsed = 0.f;
    ActionDuration = bDive ? DiveRollDuration : SlideMaxDuration;
    const float StartSpeed = GroundVelocity.Size();
    CurrentActionSpeed = bDive ? FMath::Max(DiveRollSpeed, StartSpeed) : FMath::Clamp(FMath::Max(SlideInitialSpeedFloor, StartSpeed), SlideInitialSpeedFloor, SlideMaxSpeed);
    if (bDive) DiveRollCooldownRemaining = DiveRollCooldown;

    Move->Velocity = ActionDirection * CurrentActionSpeed;
    MulticastPlayAgilityMontage(Action);
    OnAgilityStarted.Broadcast(Action);
    return true;
}

bool UIronOathAgilityComponent::TrySprintVault()
{
    if (bHistoricalChinaV201) return false;
    if (!CharacterOwner || bAgilityActive) return false;
    if (UIronOathTraversalComponent* Traversal = CharacterOwner->FindComponentByClass<UIronOathTraversalComponent>())
    {
        const UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
        const float Speed = Move ? FVector(Move->Velocity.X, Move->Velocity.Y, 0.f).Size() : 0.f;
        if (Speed < Traversal->SprintVaultMinSpeed) return false;
        return Traversal->TryTraversal();
    }
    return false;
}

bool UIronOathAgilityComponent::TrySlide()
{
    if (bHistoricalChinaV201) return false;
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CanStartAgility(false)) return false;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerTrySlide(); return true; }
    return StartActionServer(EIronOathAgilityAction::Slide);
}

bool UIronOathAgilityComponent::TryDiveRoll()
{
    if (bHistoricalChinaV201) return false;
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CanStartAgility(true)) return false;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerTryDiveRoll(); return true; }
    return StartActionServer(EIronOathAgilityAction::DiveRoll);
}

bool UIronOathAgilityComponent::TryContextAgility(bool bPreferSlide)
{
    if (bHistoricalChinaV201) return false;
    if (TrySprintVault()) return true;
    if (bPreferSlide && TrySlide()) return true;
    return TryDiveRoll();
}

void UIronOathAgilityComponent::ServerTrySlide_Implementation() { StartActionServer(EIronOathAgilityAction::Slide); }
void UIronOathAgilityComponent::ServerTryDiveRoll_Implementation() { StartActionServer(EIronOathAgilityAction::DiveRoll); }

void UIronOathAgilityComponent::TickActionServer(float DeltaTime)
{
    if (!CharacterOwner || !bAgilityActive || !GetOwner() || !GetOwner()->HasAuthority()) return;
    UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    if (!Move) { FinishActionServer(false); return; }
    if (const UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) if (!H->IsAlive()) { FinishActionServer(false); return; }
    if (const UIronOathHitReactionComponent* R = CharacterOwner->FindComponentByClass<UIronOathHitReactionComponent>()) if (R->bInRagdoll) { FinishActionServer(false); return; }
    if (!Move->IsMovingOnGround()) { FinishActionServer(false); return; }

    ActionElapsed += FMath::Max(0.f, DeltaTime);
    AgilityProgress01 = FMath::Clamp(ActionElapsed / FMath::Max(0.01f, ActionDuration), 0.f, 1.f);
    const float Decel = CurrentAction == EIronOathAgilityAction::Slide ? SlideDeceleration : DiveRollDeceleration;
    CurrentActionSpeed = FMath::Max(0.f, CurrentActionSpeed - Decel * DeltaTime);
    Move->Velocity = ActionDirection * CurrentActionSpeed;

    const bool bSlideTooSlow = CurrentAction == EIronOathAgilityAction::Slide && CurrentActionSpeed <= SlideExitSpeed;
    if (AgilityProgress01 >= 1.f || bSlideTooSlow) FinishActionServer(true);
}

void UIronOathAgilityComponent::FinishActionServer(bool bCompleted)
{
    if (!bAgilityActive) return;
    const EIronOathAgilityAction Finished = CurrentAction;
    RestoreMovement();
    bAgilityActive = false;
    CurrentAction = EIronOathAgilityAction::None;
    CurrentState = EIronOathAgilityState::Idle;
    AgilityProgress01 = 0.f;
    CurrentActionSpeed = 0.f;
    ActionElapsed = ActionDuration = 0.f;
    OnAgilityFinished.Broadcast(Finished);
}

void UIronOathAgilityComponent::CancelAgility()
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerCancelAgility(); return; }
    FinishActionServer(false);
}
void UIronOathAgilityComponent::ServerCancelAgility_Implementation() { FinishActionServer(false); }

void UIronOathAgilityComponent::MulticastPlayAgilityMontage_Implementation(EIronOathAgilityAction Action)
{
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CharacterOwner || !CharacterOwner->GetMesh()) return;
    UAnimInstance* Anim = CharacterOwner->GetMesh()->GetAnimInstance();
    if (!Anim) return;
    UAnimMontage* Montage = nullptr;
    if (Action == EIronOathAgilityAction::Slide && !SlideMontage.IsNull()) Montage = SlideMontage.LoadSynchronous();
    else if (Action == EIronOathAgilityAction::DiveRoll && !DiveRollMontage.IsNull()) Montage = DiveRollMontage.LoadSynchronous();
    if (Montage) Anim->Montage_Play(Montage, 1.f);
}

void UIronOathAgilityComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    DiveRollCooldownRemaining = FMath::Max(0.f, DiveRollCooldownRemaining - DeltaTime);
    const float TargetAlpha = bAgilityActive ? 1.f : 0.f;
    AgilityLayerAlpha = FMath::FInterpTo(AgilityLayerAlpha, TargetAlpha, DeltaTime, bAgilityActive ? 18.f : 12.f);
    if (GetOwner() && GetOwner()->HasAuthority() && bAgilityActive) TickActionServer(DeltaTime);
}
