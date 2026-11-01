#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathSwimmingComponent.generated.h"

class ACharacter;

UENUM(BlueprintType)
enum class EIronOathSwimState : uint8
{
    Dry,
    SurfaceIdle,
    SurfaceMove,
    DiveTransition,
    UnderwaterIdle,
    UnderwaterMove,
    Ascending,
    Descending
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathSwimStateChangedSignature, EIronOathSwimState, PreviousState, EIronOathSwimState, NewState);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathSwimmingComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathSwimmingComponent();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming") bool bAutoTuneCharacterMovement = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming") bool bAutoInferSurfaceFromPhysicsVolume = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming") bool bAllowDive = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming") bool bAllowFastSwim = true;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="10.0")) float SurfaceSwimSpeed = 260.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="10.0")) float UnderwaterSwimSpeed = 320.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="10.0")) float FastSwimSpeed = 420.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="0.0")) float SwimmingBrakingDeceleration = 180.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="0.0", ClampMax="2.0")) float SurfaceBuoyancy = 1.05f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="0.0", ClampMax="2.0")) float UnderwaterBuoyancy = 1.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="0.0")) float UnderwaterEnterHeadDepth = 22.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="0.0")) float SurfaceReturnHeadDepth = 8.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="0.0")) float DiveAutoInputScale = 0.55f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning", meta=(ClampMin="0.0")) float SwimStateInterpSpeed = 8.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Swimming|Tuning") FName HeadBoneName = TEXT("head");

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Swimming") bool bIsSwimming = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Swimming") bool bIsUnderwater = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Swimming") bool bIsSurfaceSwimming = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Swimming") bool bHasWaterSurface = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Swimming") float WaterSurfaceZ = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Swimming") float HeadDepthCm = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Swimming") EIronOathSwimState CurrentSwimState = EIronOathSwimState::Dry;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimVerticalSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimDirection = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimPitch = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") bool bDiveRequested = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") bool bFastSwimRequested = false;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Swimming") FIronOathSwimStateChangedSignature OnSwimStateChanged;

    UFUNCTION(BlueprintCallable, Category="IronOath|Swimming") void SetExternalWaterSurface(float InSurfaceZ, bool bValid = true);
    UFUNCTION(BlueprintCallable, Category="IronOath|Swimming") void ClearExternalWaterSurface();
    UFUNCTION(BlueprintCallable, Category="IronOath|Swimming") void SetDiveRequested(bool bRequested);
    UFUNCTION(BlueprintCallable, Category="IronOath|Swimming") void SetFastSwimRequested(bool bRequested);
    UFUNCTION(BlueprintCallable, Category="IronOath|Swimming") void AddSwimVerticalInput(float ScaleValue);
    UFUNCTION(BlueprintCallable, Category="IronOath|Swimming") void ResetSwimmingState();

protected:
    UFUNCTION(Server, Reliable) void ServerSetDiveRequested(bool bRequested);
    UFUNCTION(Server, Reliable) void ServerSetFastSwimRequested(bool bRequested);
    UFUNCTION(Server, Unreliable) void ServerSetExternalWaterSurface(float InSurfaceZ, bool bValid);

private:
    UPROPERTY(Transient) TObjectPtr<ACharacter> CharacterOwner = nullptr;
    bool bExternalSurfaceOverride = false;
    float ExternalSurfaceZ = 0.f;
    bool bHadMovementDefaults = false;
    bool bMovementTuningApplied = false;
    float OriginalMaxSwimSpeed = 300.f;
    float OriginalBrakingDecelerationSwimming = 0.f;
    float OriginalBuoyancy = 1.f;
    EIronOathSwimState PreviousState = EIronOathSwimState::Dry;

    void CacheMovementDefaults();
    void RestoreMovementDefaults();
    void UpdateWaterSurface();
    float ResolveHeadWorldZ() const;
    void ResolveSwimState(float DeltaTime);
    void ApplyMovementTuning();
};
