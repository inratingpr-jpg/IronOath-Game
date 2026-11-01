#include "IOMineSiteActor.h"
#include "IOMineFaceActor.h"
#include "TimerManager.h"

AIOMineSiteActor::AIOMineSiteActor()
{
    bReplicates = true;
    PrimaryActorTick.bCanEverTick = false;
}

void AIOMineSiteActor::BeginPlay()
{
    Super::BeginPlay();

    if (!HasAuthority()) return;

    int32 ActiveCount = 0;
    for (AIOMineFaceActor* Face : Faces)
    {
        if (!Face) continue;
        Face->MineSite = this;
        if (Face->IsActiveFace()) ++ActiveCount;
    }

    if (ActiveCount == 0 && Faces.Num() > 0)
    {
        for (AIOMineFaceActor* Face : Faces)
        {
            if (Face)
            {
                Face->ActivateFace();
                break;
            }
        }
    }
}

void AIOMineSiteActor::NotifyFaceExhausted(AIOMineFaceActor* ExhaustedFace)
{
    if (!HasAuthority() || !ExhaustedFace) return;
    LastExhaustedFace = ExhaustedFace;
    GetWorldTimerManager().ClearTimer(AlternateFaceTimer);
    GetWorldTimerManager().SetTimer(
        AlternateFaceTimer,
        this,
        &AIOMineSiteActor::ActivateAlternateFace,
        AlternateFaceActivationDelaySeconds,
        false
    );
}

void AIOMineSiteActor::ActivateAlternateFace()
{
    if (!HasAuthority()) return;

    TArray<AIOMineFaceActor*> Candidates;
    for (AIOMineFaceActor* Face : Faces)
    {
        if (!Face || Face == LastExhaustedFace.Get() || Face->IsActiveFace()) continue;
        Candidates.Add(Face);
    }

    if (Candidates.Num() == 0)
    {
        for (AIOMineFaceActor* Face : Faces)
        {
            if (Face && !Face->IsActiveFace()) Candidates.Add(Face);
        }
    }

    if (Candidates.Num() > 0)
    {
        Candidates[FMath::RandRange(0, Candidates.Num() - 1)]->ActivateFace();
    }
}
