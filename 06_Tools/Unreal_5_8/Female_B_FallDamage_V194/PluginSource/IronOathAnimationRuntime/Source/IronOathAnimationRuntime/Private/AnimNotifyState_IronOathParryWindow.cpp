#include "AnimNotifyState_IronOathParryWindow.h"
#include "IronOathHealthDefenseComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"

void UAnimNotifyState_IronOathParryWindow::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
    Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);
    if (!MeshComp) return;
    if (AActor* Owner = MeshComp->GetOwner())
        if (UIronOathHealthDefenseComponent* Defense = Owner->FindComponentByClass<UIronOathHealthDefenseComponent>())
            Defense->OpenParryWindowForSeconds(FMath::Max(0.01f, TotalDuration));
}

void UAnimNotifyState_IronOathParryWindow::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
    Super::NotifyEnd(MeshComp, Animation, EventReference);
    if (!MeshComp) return;
    if (AActor* Owner = MeshComp->GetOwner())
        if (UIronOathHealthDefenseComponent* Defense = Owner->FindComponentByClass<UIronOathHealthDefenseComponent>())
            Defense->SetParryWindowOpen(false);
}
