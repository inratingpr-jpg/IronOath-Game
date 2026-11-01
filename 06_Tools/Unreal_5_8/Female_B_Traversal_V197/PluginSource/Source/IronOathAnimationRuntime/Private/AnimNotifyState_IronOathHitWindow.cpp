#include "AnimNotifyState_IronOathHitWindow.h"
#include "IronOathFemaleBAnimInstance.h"
#include "IronOathWeaponTraceComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"

void UAnimNotifyState_IronOathHitWindow::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
    Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);
    if (!MeshComp) return;
    if (auto* I=Cast<UIronOathFemaleBAnimInstance>(MeshComp->GetAnimInstance())) I->SetCombatHitWindow(true);
    if (AActor* Owner=MeshComp->GetOwner())
        if (auto* Trace=Owner->FindComponentByClass<UIronOathWeaponTraceComponent>()) Trace->BeginWeaponTrace();
}

void UAnimNotifyState_IronOathHitWindow::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
    Super::NotifyEnd(MeshComp, Animation, EventReference);
    if (!MeshComp) return;
    if (auto* I=Cast<UIronOathFemaleBAnimInstance>(MeshComp->GetAnimInstance())) I->SetCombatHitWindow(false);
    if (AActor* Owner=MeshComp->GetOwner())
        if (auto* Trace=Owner->FindComponentByClass<UIronOathWeaponTraceComponent>()) Trace->EndWeaponTrace();
}
