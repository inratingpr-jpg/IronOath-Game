#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IOBuildingPlacementComponent.generated.h"

USTRUCT(BlueprintType)
struct FIOPlacementResult
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly) bool bValid = false;
    UPROPERTY(BlueprintReadOnly) FVector GroundLocation = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly) FVector GroundNormal = FVector::UpVector;
    UPROPERTY(BlueprintReadOnly) float SlopeDegrees = 90.f;
    UPROPERTY(BlueprintReadOnly) FString Reason;
};

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATH_API UIOBuildingPlacementComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UIOBuildingPlacementComponent();

    UFUNCTION(BlueprintCallable, Category="IronOath|Building")
    FIOPlacementResult ValidateFoundationPlacement(const FVector& DesiredLocation, const FRotator& DesiredRotation, const FVector& HalfExtents) const;

protected:
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Building")
    float MaxFoundationSlopeDegrees = 12.f;

    UPROPERTY(EditDefaultsOnly, Category="IronOath|Building")
    float GroundTraceHalfHeight = 250.f;
};
