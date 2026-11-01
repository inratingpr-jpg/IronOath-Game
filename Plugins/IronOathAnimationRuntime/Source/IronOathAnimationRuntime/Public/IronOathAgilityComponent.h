#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathAgilityComponent.generated.h"

class ACharacter;
class UAnimMontage;

UENUM(BlueprintType)
enum class EIronOathAgilityAction : uint8
{
    None,
    Slide,
    DiveRoll
};

UENUM(BlueprintType)
enum class EIronOathAgilityState : uint8
{
    Idle,
    Active,
    Recovering
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathAgilityActionSignature, EIronOathAgilityAction, Action);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathAgilityComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathAgilityComponent();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    // V201: modern slide/dive-roll/sprint-vault actions are disabled in XII-century survival mode.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Historical") bool bHistoricalChinaV201 = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility") bool bAuthorityOnly = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility") bool bAutoLoadFemaleBV198Montages = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility") bool bCancelCombatOnAgility = true;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Slide", meta=(ClampMin="0.0")) float SlideMinStartSpeed = 360.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Slide", meta=(ClampMin="0.1")) float SlideMaxDuration = 0.92f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Slide", meta=(ClampMin="0.0")) float SlideInitialSpeedFloor = 520.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Slide", meta=(ClampMin="0.0")) float SlideMaxSpeed = 760.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Slide", meta=(ClampMin="0.0")) float SlideDeceleration = 390.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Slide", meta=(ClampMin="0.0")) float SlideExitSpeed = 180.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Slide", meta=(ClampMin="0.0")) float SlideGroundFriction = 0.35f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Slide", meta=(ClampMin="0.0")) float SlideBraking = 120.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|DiveRoll", meta=(ClampMin="0.0")) float DiveRollMinStartSpeed = 220.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|DiveRoll", meta=(ClampMin="0.1")) float DiveRollDuration = 0.74f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|DiveRoll", meta=(ClampMin="0.0")) float DiveRollSpeed = 600.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|DiveRoll", meta=(ClampMin="0.0")) float DiveRollDeceleration = 280.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|DiveRoll", meta=(ClampMin="0.0")) float DiveRollCooldown = 0.35f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Assets") TSoftObjectPtr<UAnimMontage> SlideMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Agility|Assets") TSoftObjectPtr<UAnimMontage> DiveRollMontage;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Agility") bool bAgilityActive = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Agility") EIronOathAgilityAction CurrentAction = EIronOathAgilityAction::None;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Agility") EIronOathAgilityState CurrentState = EIronOathAgilityState::Idle;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Agility") float AgilityProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Agility") float CurrentActionSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Agility") float AgilityLayerAlpha = 0.f;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Agility") FIronOathAgilityActionSignature OnAgilityStarted;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Agility") FIronOathAgilityActionSignature OnAgilityFinished;

    UFUNCTION(BlueprintCallable, Category="IronOath|Agility") bool TrySprintVault();
    UFUNCTION(BlueprintCallable, Category="IronOath|Agility") bool TrySlide();
    UFUNCTION(BlueprintCallable, Category="IronOath|Agility") bool TryDiveRoll();
    UFUNCTION(BlueprintCallable, Category="IronOath|Agility") bool TryContextAgility(bool bPreferSlide = false);
    UFUNCTION(BlueprintCallable, Category="IronOath|Agility") void CancelAgility();
    UFUNCTION(BlueprintCallable, Category="IronOath|Agility") void LoadDefaultFemaleBV198Montages();

protected:
    UFUNCTION(Server, Reliable) void ServerTrySlide();
    UFUNCTION(Server, Reliable) void ServerTryDiveRoll();
    UFUNCTION(Server, Reliable) void ServerCancelAgility();
    UFUNCTION(NetMulticast, Reliable) void MulticastPlayAgilityMontage(EIronOathAgilityAction Action);

private:
    UPROPERTY(Transient) TObjectPtr<ACharacter> CharacterOwner = nullptr;
    FVector ActionDirection = FVector::ForwardVector;
    float ActionElapsed = 0.f;
    float ActionDuration = 0.f;
    float DiveRollCooldownRemaining = 0.f;
    bool bWasCrouchedBeforeAction = false;
    bool bMovementCached = false;
    float PreviousGroundFriction = 8.f;
    float PreviousBrakingWalking = 2048.f;
    float PreviousMaxWalkSpeed = 600.f;
    float PreviousMaxWalkSpeedCrouched = 300.f;

    bool CanStartAgility(bool bForDiveRoll) const;
    bool StartActionServer(EIronOathAgilityAction Action);
    void TickActionServer(float DeltaTime);
    void FinishActionServer(bool bCompleted);
    void CacheMovement();
    void ApplyLowProfileMovement();
    void RestoreMovement();
};
