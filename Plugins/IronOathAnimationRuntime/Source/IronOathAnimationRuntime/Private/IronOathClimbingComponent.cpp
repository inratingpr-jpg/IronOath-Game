#include "IronOathClimbingComponent.h"
#include "IronOathLadderComponent.h"
#include "IronOathHealthDefenseComponent.h"
#include "IronOathHitReactionComponent.h"
#include "IronOathLedgeComponent.h"
#include "IronOathSwimmingComponent.h"
#include "IronOathAgilityComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Net/UnrealNetwork.h"
#include "Engine/World.h"

UIronOathClimbingComponent::UIronOathClimbingComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    SetIsReplicatedByDefault(true);
}

void UIronOathClimbingComponent::BeginPlay()
{
    Super::BeginPlay();
    CharacterOwner = Cast<ACharacter>(GetOwner());
}

void UIronOathClimbingComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (bIsClimbing) RestoreMovement(false);
    Super::EndPlay(EndPlayReason);
}

void UIronOathClimbingComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathClimbingComponent, bIsClimbing);
    DOREPLIFETIME(UIronOathClimbingComponent, CurrentClimbState);
    DOREPLIFETIME(UIronOathClimbingComponent, ActiveLadderActor);
    DOREPLIFETIME(UIronOathClimbingComponent, ClimbAxis);
    DOREPLIFETIME(UIronOathClimbingComponent, bFastClimbRequested);
}

UIronOathLadderComponent* UIronOathClimbingComponent::GetActiveLadder() const
{
    return ActiveLadderActor ? ActiveLadderActor->FindComponentByClass<UIronOathLadderComponent>() : nullptr;
}

bool UIronOathClimbingComponent::CanStartClimb(AActor* LadderActor) const
{
    if (!CharacterOwner || !LadderActor || bIsClimbing) return false;
    const UIronOathLadderComponent* Ladder = LadderActor->FindComponentByClass<UIronOathLadderComponent>();
    if (!Ladder || !Ladder->bClimbEnabled) return false;
    if (const UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) if (!H->IsAlive()) return false;
    if (const UIronOathHitReactionComponent* R = CharacterOwner->FindComponentByClass<UIronOathHitReactionComponent>()) if (R->bInRagdoll || R->bRecoveryInProgress) return false;
    if (const UIronOathAgilityComponent* A = CharacterOwner->FindComponentByClass<UIronOathAgilityComponent>()) if (A->bAgilityActive) return false;
    if (const UIronOathLedgeComponent* L = CharacterOwner->FindComponentByClass<UIronOathLedgeComponent>()) if (L->bLedgeActive) return false;
    return true;
}

void UIronOathClimbingComponent::CacheMovement()
{
    if (bCachedMovement || !CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        PreviousMovementMode = static_cast<uint8>(M->MovementMode);
        PreviousCustomMode = M->CustomMovementMode;
        PreviousMaxFlySpeed = M->MaxFlySpeed;
        PreviousBrakingFlying = M->BrakingDecelerationFlying;
        bCachedMovement = true;
    }
}

void UIronOathClimbingComponent::ApplyClimbMovementMode()
{
    if (!CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        if (M->MovementMode != MOVE_Flying) M->SetMovementMode(MOVE_Flying);
        M->MaxFlySpeed = bFastClimbRequested && bAllowFastClimb ? FastClimbSpeed : ClimbSpeed;
        M->BrakingDecelerationFlying = 2048.f;
        M->Velocity = FVector::ZeroVector;
    }
}

void UIronOathClimbingComponent::RestoreMovement(bool bDropToFall)
{
    if (!CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        M->MaxFlySpeed = PreviousMaxFlySpeed;
        M->BrakingDecelerationFlying = PreviousBrakingFlying;
        if (bDropToFall) M->SetMovementMode(MOVE_Falling);
        else M->SetMovementMode(MOVE_Walking);
    }
    bCachedMovement = false;
}

void UIronOathClimbingComponent::SetState(EIronOathClimbState NewState)
{
    if (CurrentClimbState == NewState) return;
    const EIronOathClimbState Old = CurrentClimbState;
    CurrentClimbState = NewState;
    OnClimbStateChanged.Broadcast(Old, NewState);
}

void UIronOathClimbingComponent::BeginTransition(EIronOathClimbState NewState, const FVector& TargetLocation, const FRotator& TargetRotation, float Duration)
{
    if (!CharacterOwner) return;
    TransitionStartLocation = CharacterOwner->GetActorLocation();
    TransitionStartRotation = CharacterOwner->GetActorRotation();
    TransitionTargetLocation = TargetLocation;
    TransitionTargetRotation = TargetRotation;
    TransitionElapsed = 0.f;
    TransitionDuration = FMath::Max(0.05f, Duration);
    SetState(NewState);
}

bool UIronOathClimbingComponent::BeginLadderInternal(AActor* LadderActor, bool bFromTop)
{
    if (!CanStartClimb(LadderActor)) return false;
    ActiveLadderActor = LadderActor;
    UIronOathLadderComponent* Ladder = GetActiveLadder();
    if (!Ladder) { ActiveLadderActor = nullptr; return false; }
    CacheMovement();
    if (UIronOathSwimmingComponent* Swim = CharacterOwner->FindComponentByClass<UIronOathSwimmingComponent>()) Swim->ResetSwimmingState();
    bIsClimbing = true;
    ClimbAxis = 0.f;
    ApplyClimbMovementMode();
    if (bFromTop) BeginTransition(EIronOathClimbState::EnterTop, Ladder->GetClimbLinePoint(Ladder->LadderHeight - 4.f), Ladder->GetCharacterFacingRotation(), TopEntrySeconds);
    else BeginTransition(EIronOathClimbState::EnterBottom, Ladder->GetClimbLinePoint(4.f), Ladder->GetCharacterFacingRotation(), BottomEntrySeconds);
    UpdateRungTargets();
    return true;
}

bool UIronOathClimbingComponent::TryFindAndBeginLadder(bool bFromTop)
{
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    UWorld* World = GetWorld();
    if (!CharacterOwner || !World) return false;
    const FVector Start = CharacterOwner->GetActorLocation() + FVector::UpVector * AutoDetectVerticalOffset;
    const FVector End = Start + CharacterOwner->GetActorForwardVector() * AutoDetectDistance;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathLadderDetect), false, CharacterOwner);
    FHitResult Hit;
    if (!World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params) || !Hit.GetActor()) return false;
    if (!Hit.GetActor()->FindComponentByClass<UIronOathLadderComponent>()) return false;
    return RequestBeginLadder(Hit.GetActor(), bFromTop);
}

bool UIronOathClimbingComponent::RequestBeginLadder(AActor* LadderActor, bool bFromTop)
{
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CharacterOwner) return false;
    if (!GetOwner()->HasAuthority())
    {
        ServerRequestBeginLadder(LadderActor, bFromTop);
        return CanStartClimb(LadderActor);
    }
    return BeginLadderInternal(LadderActor, bFromTop);
}
void UIronOathClimbingComponent::ServerRequestBeginLadder_Implementation(AActor* LadderActor, bool bFromTop) { BeginLadderInternal(LadderActor, bFromTop); }

void UIronOathClimbingComponent::SetClimbInput(float AxisValue)
{
    const float V = FMath::Clamp(AxisValue, -1.f, 1.f);
    ClimbAxis = V;
    if (!GetOwner()->HasAuthority()) ServerSetClimbInput(V);
}
void UIronOathClimbingComponent::ServerSetClimbInput_Implementation(float AxisValue) { ClimbAxis = FMath::Clamp(AxisValue, -1.f, 1.f); }

void UIronOathClimbingComponent::SetFastClimbRequested(bool bRequested)
{
    bFastClimbRequested = bRequested && bAllowFastClimb;
    if (!GetOwner()->HasAuthority()) ServerSetFastClimbRequested(bFastClimbRequested);
}
void UIronOathClimbingComponent::ServerSetFastClimbRequested_Implementation(bool bRequested) { bFastClimbRequested = bRequested && bAllowFastClimb; }

void UIronOathClimbingComponent::RequestExitLadder(bool bAtTop)
{
    if (!GetOwner()->HasAuthority()) { ServerRequestExitLadder(bAtTop); return; }
    UIronOathLadderComponent* Ladder = GetActiveLadder();
    if (!bIsClimbing || !Ladder) return;
    BeginTransition(bAtTop ? EIronOathClimbState::ExitTop : EIronOathClimbState::ExitBottom,
                    bAtTop ? Ladder->GetTopExitWorld() : Ladder->GetBottomExitWorld(), Ladder->GetCharacterFacingRotation(),
                    bAtTop ? TopExitSeconds : BottomExitSeconds);
}
void UIronOathClimbingComponent::ServerRequestExitLadder_Implementation(bool bAtTop) { RequestExitLadder(bAtTop); }

void UIronOathClimbingComponent::CancelClimb(bool bDropToFall)
{
    if (!GetOwner()->HasAuthority()) { ServerCancelClimb(bDropToFall); return; }
    if (!bIsClimbing) return;
    bIsClimbing = false; ClimbAxis = 0.f; CurrentClimbSpeed = 0.f; ClimbIKAlpha = 0.f; ActiveLadderActor = nullptr;
    SetState(EIronOathClimbState::None);
    RestoreMovement(bDropToFall);
}
void UIronOathClimbingComponent::ServerCancelClimb_Implementation(bool bDropToFall) { CancelClimb(bDropToFall); }

void UIronOathClimbingComponent::FinishTransition()
{
    if (!CharacterOwner) return;
    if (CurrentClimbState == EIronOathClimbState::EnterBottom || CurrentClimbState == EIronOathClimbState::EnterTop)
    {
        SetState(EIronOathClimbState::Paused);
        return;
    }
    if (CurrentClimbState == EIronOathClimbState::ExitBottom || CurrentClimbState == EIronOathClimbState::ExitTop)
    {
        bIsClimbing = false; ClimbAxis = 0.f; CurrentClimbSpeed = 0.f; ClimbIKAlpha = 0.f; ActiveLadderActor = nullptr;
        SetState(EIronOathClimbState::None);
        RestoreMovement(false);
    }
}

void UIronOathClimbingComponent::TickTransition(float DeltaTime)
{
    if (!CharacterOwner || TransitionDuration <= 0.f) return;
    ApplyClimbMovementMode();
    TransitionElapsed = FMath::Min(TransitionDuration, TransitionElapsed + FMath::Max(0.f, DeltaTime));
    const float A = FMath::Clamp(TransitionElapsed / TransitionDuration, 0.f, 1.f);
    const float S = A * A * (3.f - 2.f * A);
    const FVector L = FMath::Lerp(TransitionStartLocation, TransitionTargetLocation, S);
    const FQuat Q = FQuat::Slerp(TransitionStartRotation.Quaternion(), TransitionTargetRotation.Quaternion(), S).GetNormalized();
    CharacterOwner->SetActorLocationAndRotation(L, Q, true, nullptr, ETeleportType::None);
    if (A >= 0.999f) FinishTransition();
}

void UIronOathClimbingComponent::TickClimb(float DeltaTime)
{
    UIronOathLadderComponent* Ladder = GetActiveLadder();
    if (!CharacterOwner || !Ladder) { if (GetOwner()->HasAuthority()) CancelClimb(true); return; }
    ApplyClimbMovementMode();
    const FVector Up = Ladder->GetLadderUp();
    const FVector Bottom = Ladder->GetBottomWorld();
    float H = FVector::DotProduct(CharacterOwner->GetActorLocation() - Bottom, Up);
    const float SpeedNow = bFastClimbRequested && bAllowFastClimb ? FastClimbSpeed : ClimbSpeed;
    H = FMath::Clamp(H + ClimbAxis * SpeedNow * DeltaTime, 0.f, Ladder->LadderHeight);
    ClimbHeightCm = H;
    ClimbProgress01 = Ladder->LadderHeight > 1.f ? H / Ladder->LadderHeight : 0.f;
    ClimbPhase01 = FMath::Frac(H / FMath::Max(1.f, Ladder->RungSpacing));
    CurrentClimbSpeed = FMath::Abs(ClimbAxis) * SpeedNow;
    SetState(FMath::Abs(ClimbAxis) > 0.05f ? EIronOathClimbState::Climbing : EIronOathClimbState::Paused);

    const FVector Target = Ladder->GetClimbLinePoint(H);
    const FVector L = FMath::VInterpTo(CharacterOwner->GetActorLocation(), Target, DeltaTime, AlignmentInterpSpeed);
    const FRotator R = FMath::RInterpTo(CharacterOwner->GetActorRotation(), Ladder->GetCharacterFacingRotation(), DeltaTime, AlignmentInterpSpeed);
    CharacterOwner->SetActorLocationAndRotation(L, R, true, nullptr, ETeleportType::None);
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement()) M->Velocity = Up * (ClimbAxis * SpeedNow);

    if (bAutoExitAtEnds && GetOwner()->HasAuthority())
    {
        if (ClimbAxis > 0.05f && H >= Ladder->LadderHeight - TopAutoExitTolerance) RequestExitLadder(true);
        else if (ClimbAxis < -0.05f && H <= BottomAutoExitTolerance) RequestExitLadder(false);
    }
}

void UIronOathClimbingComponent::UpdateRungTargets()
{
    UIronOathLadderComponent* Ladder = GetActiveLadder();
    if (!bIsClimbing || !Ladder || !CharacterOwner || !bUseRungIKTargets) { ClimbIKAlpha = 0.f; return; }
    const float H = FVector::DotProduct(CharacterOwner->GetActorLocation() - Ladder->GetBottomWorld(), Ladder->GetLadderUp());
    const float Sp = FMath::Max(1.f, Ladder->RungSpacing);
    const int32 Base = FMath::FloorToInt(H / Sp);
    const bool bEven = (Base & 1) == 0;
    const int32 LH = Base + (bEven ? 2 : 3);
    const int32 RH = Base + (bEven ? 3 : 2);
    const int32 LF = Base + (bEven ? -2 : -1);
    const int32 RF = Base + (bEven ? -1 : -2);
    LeftHandRungTargetWS  = Ladder->GetRungWorldLocation(LH, -Ladder->HandHalfWidth, 2.f);
    RightHandRungTargetWS = Ladder->GetRungWorldLocation(RH,  Ladder->HandHalfWidth, 2.f);
    LeftFootRungTargetWS  = Ladder->GetRungWorldLocation(LF, -Ladder->FootHalfWidth, 5.f);
    RightFootRungTargetWS = Ladder->GetRungWorldLocation(RF,  Ladder->FootHalfWidth, 5.f);
    const float TargetAlpha = (CurrentClimbState == EIronOathClimbState::Climbing || CurrentClimbState == EIronOathClimbState::Paused) ? 1.f : 0.6f;
    ClimbIKAlpha = FMath::FInterpTo(ClimbIKAlpha, TargetAlpha, GetWorld() ? GetWorld()->GetDeltaSeconds() : 0.016f, 12.f);
}

void UIronOathClimbingComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    const float TargetLayer = bIsClimbing ? 1.f : 0.f;
    ClimbLayerAlpha = FMath::FInterpTo(ClimbLayerAlpha, TargetLayer, DeltaTime, 10.f);
    if (!bIsClimbing) return;

    if (const UIronOathHealthDefenseComponent* H = CharacterOwner ? CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>() : nullptr)
    {
        if (!H->IsAlive()) { if (GetOwner()->HasAuthority()) CancelClimb(true); return; }
    }
    if (const UIronOathHitReactionComponent* R = CharacterOwner ? CharacterOwner->FindComponentByClass<UIronOathHitReactionComponent>() : nullptr)
    {
        if (R->bInRagdoll || R->bRecoveryInProgress) { if (GetOwner()->HasAuthority()) CancelClimb(true); return; }
    }

    const bool bCanDrive = GetOwner()->HasAuthority() || (CharacterOwner && CharacterOwner->IsLocallyControlled());
    if (bCanDrive)
    {
        switch (CurrentClimbState)
        {
        case EIronOathClimbState::EnterBottom: case EIronOathClimbState::EnterTop:
        case EIronOathClimbState::ExitBottom: case EIronOathClimbState::ExitTop: TickTransition(DeltaTime); break;
        case EIronOathClimbState::Climbing: case EIronOathClimbState::Paused: TickClimb(DeltaTime); break;
        default: break;
        }
    }
    UpdateRungTargets();
}
