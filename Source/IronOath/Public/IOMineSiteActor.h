#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "IOMineSiteActor.generated.h"

class AIOMineFaceActor;

UCLASS()
class IRONOATH_API AIOMineSiteActor : public AActor
{
    GENERATED_BODY()

public:
    AIOMineSiteActor();

    virtual void BeginPlay() override;

    void NotifyFaceExhausted(AIOMineFaceActor* ExhaustedFace);

protected:
    UPROPERTY(EditInstanceOnly, Category="IronOath|Mining")
    TArray<TObjectPtr<AIOMineFaceActor>> Faces;

    UPROPERTY(EditAnywhere, Category="IronOath|Mining", meta=(ClampMin="10.0"))
    float AlternateFaceActivationDelaySeconds = 600.f;

private:
    void ActivateAlternateFace();
    TWeakObjectPtr<AIOMineFaceActor> LastExhaustedFace;
    FTimerHandle AlternateFaceTimer;
};
