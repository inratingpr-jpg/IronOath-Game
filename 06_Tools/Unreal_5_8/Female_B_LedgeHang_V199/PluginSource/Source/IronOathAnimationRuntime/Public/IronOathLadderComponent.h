#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "IronOathLadderComponent.generated.h"

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathLadderComponent : public USceneComponent
{
    GENERATED_BODY()
public:
    UIronOathLadderComponent();

    // Convention: component +X points away from the ladder/wall toward the climber, +Z is ladder up.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder", meta=(ClampMin="60.0")) float LadderHeight = 320.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder", meta=(ClampMin="10.0")) float RungSpacing = 30.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder", meta=(ClampMin="10.0")) float CharacterStandOff = 46.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder", meta=(ClampMin="0.0")) float HandHalfWidth = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder", meta=(ClampMin="0.0")) float FootHalfWidth = 13.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder") FVector BottomEntryOffsetLocal = FVector(55.f,0.f,0.f);
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder") FVector BottomExitOffsetLocal = FVector(65.f,0.f,0.f);
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder") FVector TopEntryOffsetLocal = FVector(-50.f,0.f,20.f);
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder") FVector TopExitOffsetLocal = FVector(-65.f,0.f,30.f);
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ladder") bool bClimbEnabled = true;

    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetBottomWorld() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetTopWorld() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetLadderForward() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetLadderRight() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetLadderUp() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FRotator GetCharacterFacingRotation() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetClimbLinePoint(float HeightCm) const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetRungWorldLocation(int32 RungIndex, float LateralOffset = 0.f, float ForwardOffset = 0.f) const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") int32 GetRungCount() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetBottomEntryWorld() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetBottomExitWorld() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetTopEntryWorld() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Ladder") FVector GetTopExitWorld() const;
};
