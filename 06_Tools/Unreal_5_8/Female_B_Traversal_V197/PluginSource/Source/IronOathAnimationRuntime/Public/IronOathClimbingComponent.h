#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathClimbingComponent.generated.h"

class ACharacter;
class UIronOathLadderComponent;

UENUM(BlueprintType)
enum class EIronOathClimbState : uint8
{
    None,
    EnterBottom,
    EnterTop,
    Climbing,
    Paused,
    ExitBottom,
    ExitTop
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathClimbStateChangedSignature, EIronOathClimbState, PreviousState, EIronOathClimbState, NewState);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathClimbingComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathClimbingComponent();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="20.0")) float ClimbSpeed = 145.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="20.0")) float FastClimbSpeed = 210.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="1.0")) float AlignmentInterpSpeed = 14.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="0.05")) float BottomEntrySeconds = 0.42f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="0.05")) float TopEntrySeconds = 0.65f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="0.05")) float BottomExitSeconds = 0.38f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="0.05")) float TopExitSeconds = 0.72f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="0.0")) float TopAutoExitTolerance = 7.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="0.0")) float BottomAutoExitTolerance = 5.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing") bool bAutoExitAtEnds = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing") bool bAllowFastClimb = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing") bool bUseRungIKTargets = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing", meta=(ClampMin="20.0")) float AutoDetectDistance = 110.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Climbing") float AutoDetectVerticalOffset = 35.f;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Climbing") bool bIsClimbing = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Climbing") EIronOathClimbState CurrentClimbState = EIronOathClimbState::None;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Climbing") TObjectPtr<AActor> ActiveLadderActor = nullptr;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Climbing") float ClimbAxis = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Climbing") bool bFastClimbRequested = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float CurrentClimbSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbHeightCm = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbPhase01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") FVector LeftHandRungTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") FVector RightHandRungTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") FVector LeftFootRungTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") FVector RightFootRungTargetWS = FVector::ZeroVector;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Climbing") FIronOathClimbStateChangedSignature OnClimbStateChanged;

    UFUNCTION(BlueprintCallable, Category="IronOath|Climbing") bool RequestBeginLadder(AActor* LadderActor, bool bFromTop = false);
    UFUNCTION(BlueprintCallable, Category="IronOath|Climbing") bool TryFindAndBeginLadder(bool bFromTop = false);
    UFUNCTION(BlueprintCallable, Category="IronOath|Climbing") void SetClimbInput(float AxisValue);
    UFUNCTION(BlueprintCallable, Category="IronOath|Climbing") void SetFastClimbRequested(bool bRequested);
    UFUNCTION(BlueprintCallable, Category="IronOath|Climbing") void RequestExitLadder(bool bAtTop);
    UFUNCTION(BlueprintCallable, Category="IronOath|Climbing") void CancelClimb(bool bDropToFall = true);
    UFUNCTION(BlueprintPure, Category="IronOath|Climbing") UIronOathLadderComponent* GetActiveLadder() const;

protected:
    UFUNCTION(Server, Reliable) void ServerRequestBeginLadder(AActor* LadderActor, bool bFromTop);
    UFUNCTION(Server, Unreliable) void ServerSetClimbInput(float AxisValue);
    UFUNCTION(Server, Reliable) void ServerSetFastClimbRequested(bool bRequested);
    UFUNCTION(Server, Reliable) void ServerRequestExitLadder(bool bAtTop);
    UFUNCTION(Server, Reliable) void ServerCancelClimb(bool bDropToFall);

private:
    UPROPERTY(Transient) TObjectPtr<ACharacter> CharacterOwner = nullptr;
    float TransitionElapsed = 0.f;
    float TransitionDuration = 0.f;
    FVector TransitionStartLocation = FVector::ZeroVector;
    FRotator TransitionStartRotation = FRotator::ZeroRotator;
    FVector TransitionTargetLocation = FVector::ZeroVector;
    FRotator TransitionTargetRotation = FRotator::ZeroRotator;
    bool bCachedMovement = false;
    uint8 PreviousMovementMode = 0;
    uint8 PreviousCustomMode = 0;
    float PreviousMaxFlySpeed = 600.f;
    float PreviousBrakingFlying = 0.f;

    bool CanStartClimb(AActor* LadderActor) const;
    bool BeginLadderInternal(AActor* LadderActor, bool bFromTop);
    void BeginTransition(EIronOathClimbState NewState, const FVector& TargetLocation, const FRotator& TargetRotation, float Duration);
    void FinishTransition();
    void TickTransition(float DeltaTime);
    void TickClimb(float DeltaTime);
    void UpdateRungTargets();
    void SetState(EIronOathClimbState NewState);
    void CacheMovement();
    void ApplyClimbMovementMode();
    void RestoreMovement(bool bDropToFall);
};
