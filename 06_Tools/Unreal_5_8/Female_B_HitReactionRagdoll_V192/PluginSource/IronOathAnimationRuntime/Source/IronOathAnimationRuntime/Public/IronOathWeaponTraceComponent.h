#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "IronOathFemaleBAnimInstance.h"
#include "IronOathWeaponTraceComponent.generated.h"

class USceneComponent;
class AActor;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathWeaponTraceHitSignature, AActor*, HitActor, const FHitResult&, HitResult);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathWeaponSwingSignature, int32, SwingSerial);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathWeaponTraceComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathWeaponTraceComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace") bool bAuthorityOnly = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace") TEnumAsByte<ECollisionChannel> TraceChannel = ECC_Visibility;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace", meta=(ClampMin="0.5", ClampMax="30.0")) float TraceRadius = 4.5f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace", meta=(ClampMin="2", ClampMax="12")) int32 BladeSamples = 5;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace") FName TraceBaseSocket = TEXT("Trace_Base");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace") FName TraceTipSocket = TEXT("Trace_Tip");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace") bool bAutoFindWeaponSource = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace|Debug") bool bDebugDraw = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponTrace|Debug") float DebugDrawTime = 0.06f;

    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponTrace") TObjectPtr<USceneComponent> WeaponSourceComponent = nullptr;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponTrace") bool bTraceActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponTrace") int32 SwingSerial = 0;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponTrace") int32 UniqueHitCount = 0;

    UPROPERTY(BlueprintAssignable, Category="IronOath|WeaponTrace") FIronOathWeaponTraceHitSignature OnWeaponTraceHit;
    UPROPERTY(BlueprintAssignable, Category="IronOath|WeaponTrace") FIronOathWeaponSwingSignature OnSwingStarted;
    UPROPERTY(BlueprintAssignable, Category="IronOath|WeaponTrace") FIronOathWeaponSwingSignature OnSwingEnded;

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponTrace")
    bool SetWeaponSource(USceneComponent* NewSource, FName NewBaseSocket, FName NewTipSocket);

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponTrace")
    void ClearWeaponSource();

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponTrace")
    bool AutoFindTraceSource();

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponTrace")
    void ConfigureForGripMode(EIronOathHandGripMode GripMode);

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponTrace")
    bool BeginWeaponTrace();

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponTrace")
    void EndWeaponTrace();

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponTrace")
    void ResetHitRegistry();

    UFUNCTION(BlueprintPure, Category="IronOath|WeaponTrace")
    bool HasValidTraceSource() const;

private:
    FVector PreviousBaseWS = FVector::ZeroVector;
    FVector PreviousTipWS = FVector::ZeroVector;
    bool bHasPreviousSample = false;
    TSet<TWeakObjectPtr<AActor>> HitActorsThisSwing;

    bool CanRunAuthoritativeTrace() const;
    bool ResolveCurrentEndpoints(FVector& OutBaseWS, FVector& OutTipWS) const;
    void PerformSweptTrace(const FVector& CurrentBaseWS, const FVector& CurrentTipWS);
    bool IsValidNewHit(const FHitResult& Hit) const;
};
