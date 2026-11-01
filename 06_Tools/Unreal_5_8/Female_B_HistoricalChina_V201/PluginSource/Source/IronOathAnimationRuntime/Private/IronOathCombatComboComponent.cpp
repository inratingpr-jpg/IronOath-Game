#include "IronOathCombatComboComponent.h"
#include "IronOathWeaponTraceComponent.h"
#include "IronOathAgilityComponent.h"
#include "IronOathLedgeComponent.h"
#include "Animation/AnimMontage.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"

UIronOathCombatComboComponent::UIronOathCombatComboComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.bStartWithTickEnabled = true;
}

void UIronOathCombatComboComponent::BeginPlay()
{
    Super::BeginPlay();
    if (!CharacterMesh && GetOwner()) CharacterMesh = GetOwner()->FindComponentByClass<USkeletalMeshComponent>();
    if (bAutoLoadV189Montages) AutoLoadKnownV189Montages();
    BindTraceIfAvailable();
    SetCombatWeaponMode(CombatWeaponMode);
}

void UIronOathCombatComboComponent::SetCharacterMesh(USkeletalMeshComponent* NewMesh)
{
    CharacterMesh = NewMesh;
}

UIronOathFemaleBAnimInstance* UIronOathCombatComboComponent::GetIronOathAnimInstance() const
{
    return CharacterMesh ? Cast<UIronOathFemaleBAnimInstance>(CharacterMesh->GetAnimInstance()) : nullptr;
}

void UIronOathCombatComboComponent::BindTraceIfAvailable()
{
    if (!bAutoBindWeaponTrace || !GetOwner()) return;
    UIronOathWeaponTraceComponent* Trace = GetOwner()->FindComponentByClass<UIronOathWeaponTraceComponent>();
    if (Trace && Trace != BoundTraceComponent)
    {
        if (BoundTraceComponent) BoundTraceComponent->OnWeaponTraceHit.RemoveDynamic(this, &UIronOathCombatComboComponent::HandleWeaponTraceHit);
        BoundTraceComponent = Trace;
        BoundTraceComponent->OnWeaponTraceHit.AddUniqueDynamic(this, &UIronOathCombatComboComponent::HandleWeaponTraceHit);
    }
}

void UIronOathCombatComboComponent::SetCombatWeaponMode(EIronOathHandGripMode NewMode)
{
    CombatWeaponMode = NewMode;
    if (UIronOathFemaleBAnimInstance* Anim = GetIronOathAnimInstance()) Anim->SetHandGripMode(NewMode, NewMode != EIronOathHandGripMode::None, false);
    if (GetOwner()) if (UIronOathWeaponTraceComponent* Trace=GetOwner()->FindComponentByClass<UIronOathWeaponTraceComponent>()) Trace->ConfigureForGripMode(NewMode);
}

EIronOathCombatAction UIronOathCombatComboComponent::FirstLightForMode() const
{
    switch (CombatWeaponMode)
    {
        case EIronOathHandGripMode::Knife: return EIronOathCombatAction::KnifeLight1;
        case EIronOathHandGripMode::Sword: return EIronOathCombatAction::SwordLight1;
        case EIronOathHandGripMode::Axe: return EIronOathCombatAction::AxeLight;
        case EIronOathHandGripMode::Pickaxe: return EIronOathCombatAction::PickaxeCombat;
        case EIronOathHandGripMode::Spear: return EIronOathCombatAction::SpearThrust1;
        default: return EIronOathCombatAction::None;
    }
}

EIronOathCombatAction UIronOathCombatComboComponent::HeavyForMode() const
{
    switch (CombatWeaponMode)
    {
        case EIronOathHandGripMode::Knife: return EIronOathCombatAction::KnifeHeavy;
        case EIronOathHandGripMode::Sword: return EIronOathCombatAction::SwordHeavy;
        case EIronOathHandGripMode::Axe: return EIronOathCombatAction::AxeHeavy;
        case EIronOathHandGripMode::Pickaxe: return EIronOathCombatAction::PickaxeCombat;
        case EIronOathHandGripMode::Spear: return EIronOathCombatAction::SpearHeavyThrust;
        default: return EIronOathCombatAction::None;
    }
}

EIronOathCombatAction UIronOathCombatComboComponent::NextLightAction(EIronOathCombatAction Current) const
{
    switch (Current)
    {
        case EIronOathCombatAction::KnifeLight1: return EIronOathCombatAction::KnifeLight2;
        case EIronOathCombatAction::KnifeLight2: return EIronOathCombatAction::KnifeLight1;
        case EIronOathCombatAction::SwordLight1: return EIronOathCombatAction::SwordLight2;
        case EIronOathCombatAction::SwordLight2: return EIronOathCombatAction::SwordLight1;
        case EIronOathCombatAction::SpearThrust1: return EIronOathCombatAction::SpearThrust2;
        case EIronOathCombatAction::SpearThrust2: return EIronOathCombatAction::SpearSweep;
        case EIronOathCombatAction::SpearSweep: return EIronOathCombatAction::SpearThrust1;
        case EIronOathCombatAction::AxeLight: return EIronOathCombatAction::AxeLight;
        case EIronOathCombatAction::PickaxeCombat: return EIronOathCombatAction::PickaxeCombat;
        default: return FirstLightForMode();
    }
}

bool UIronOathCombatComboComponent::RequestLightAttack()
{
    UIronOathFemaleBAnimInstance* Anim = GetIronOathAnimInstance();
    const EIronOathCombatAction Desired = (Anim && Anim->bCombatActionActive) ? NextLightAction(Anim->ActiveCombatAction) : FirstLightForMode();
    return QueueOrStart(Desired, 1.f);
}

bool UIronOathCombatComboComponent::RequestHeavyAttack()
{
    return QueueOrStart(HeavyForMode(), 1.25f);
}

bool UIronOathCombatComboComponent::RequestToolAction(EIronOathCombatAction ToolAction)
{
    if (ToolAction != EIronOathCombatAction::AxeChopWood && ToolAction != EIronOathCombatAction::PickaxeMine) return false;
    return QueueOrStart(ToolAction, 1.05f);
}

bool UIronOathCombatComboComponent::QueueOrStart(EIronOathCombatAction Desired, float Strength)
{
    if (Desired == EIronOathCombatAction::None || RequestCooldownRemaining > 0.f) return false;
    if (GetOwner()) if (const UIronOathAgilityComponent* Agility = GetOwner()->FindComponentByClass<UIronOathAgilityComponent>()) if (Agility->bAgilityActive) return false;
    if (GetOwner()) if (const UIronOathLedgeComponent* Ledge = GetOwner()->FindComponentByClass<UIronOathLedgeComponent>()) if (Ledge->bLedgeActive) return false;
    RequestCooldownRemaining = FMath::Max(0.01f, MinAttackRequestInterval);
    UIronOathFemaleBAnimInstance* Anim = GetIronOathAnimInstance();
    if (!Anim || !Anim->bCombatActionActive) return PlayCombatAction(Desired, 0, Strength);

    PendingAction = Desired;
    PendingStrength = Strength;
    PendingTimeRemaining = FMath::Max(0.05f, InputBufferSeconds);
    bPendingAttack = true;
    OnComboQueued.Broadcast(Desired, LocalComboIndex+1);
    TryConsumePending();
    return true;
}

void UIronOathCombatComboComponent::TryConsumePending()
{
    if (!bPendingAttack) return;
    UIronOathFemaleBAnimInstance* Anim = GetIronOathAnimInstance();
    if (!Anim || !Anim->bCombatActionActive || !Anim->bComboWindowOpen) return;
    Anim->QueueComboInput();
    if (!Anim->ConsumeQueuedCombo()) return;
    const EIronOathCombatAction Action = PendingAction;
    const float Strength = PendingStrength;
    bPendingAttack=false; PendingAction=EIronOathCombatAction::None; PendingTimeRemaining=0.f;
    PlayCombatAction(Action, LocalComboIndex+1, Strength);
}

UAnimMontage* UIronOathCombatComboComponent::GetMontageForAction(EIronOathCombatAction Action) const
{
    if (const TObjectPtr<UAnimMontage>* Found = ActionMontages.Find(Action)) return Found->Get();
    return nullptr;
}

bool UIronOathCombatComboComponent::PlayCombatAction(EIronOathCombatAction Action, int32 ComboIndex, float Strength)
{
    UIronOathFemaleBAnimInstance* Anim = GetIronOathAnimInstance();
    UAnimMontage* Montage = GetMontageForAction(Action);
    if (!Anim || !Montage) return false;
    const float Played = Anim->Montage_Play(Montage, 1.f);
    if (Played <= 0.f) return false;

    LocalComboIndex = FMath::Max(0, ComboIndex);
    LastStartedAction = Action;
    ActiveMontage = Montage;
    Anim->BeginCombatAction(Action, LocalComboIndex, Strength);
    OnActionStarted.Broadcast(Action, LocalComboIndex);
    return true;
}

void UIronOathCombatComboComponent::CancelCombat(bool bInterrupted)
{
    UIronOathFemaleBAnimInstance* Anim = GetIronOathAnimInstance();
    if (Anim)
    {
        if (ActiveMontage.IsValid()) Anim->Montage_Stop(0.12f, ActiveMontage.Get());
        if (Anim->bCombatActionActive) Anim->EndCombatAction(bInterrupted);
    }
    if (GetOwner()) if (UIronOathWeaponTraceComponent* Trace=GetOwner()->FindComponentByClass<UIronOathWeaponTraceComponent>()) Trace->EndWeaponTrace();
    bPendingAttack=false; PendingAction=EIronOathCombatAction::None; PendingTimeRemaining=0.f;
    ActiveMontage.Reset();
}

float UIronOathCombatComboComponent::GetRecommendedHitStopSeconds(EIronOathCombatAction Action) const
{
    switch (Action)
    {
        case EIronOathCombatAction::KnifeHeavy:
        case EIronOathCombatAction::SwordHeavy:
        case EIronOathCombatAction::AxeHeavy:
        case EIronOathCombatAction::SpearHeavyThrust:
        case EIronOathCombatAction::PickaxeMine:
        case EIronOathCombatAction::AxeChopWood: return FMath::Max(0.f, HeavyHitStopSeconds);
        default: return FMath::Max(0.f, LightHitStopSeconds);
    }
}

void UIronOathCombatComboComponent::HandleWeaponTraceHit(AActor* HitActor, const FHitResult& HitResult)
{
    UIronOathFemaleBAnimInstance* Anim = GetIronOathAnimInstance();
    const EIronOathCombatAction Action = Anim ? Anim->ActiveCombatAction : LastStartedAction;
    OnCombatHitConfirmed.Broadcast(Action, HitActor, HitResult, GetRecommendedHitStopSeconds(Action));
}

void UIronOathCombatComboComponent::AutoLoadKnownV189Montages()
{
    struct FEntry { EIronOathCombatAction A; const TCHAR* Path; };
    const FEntry Entries[] = {
        {EIronOathCombatAction::KnifeLight1, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Knife_Light_01_V189.AM_FemaleB_Knife_Light_01_V189")},
        {EIronOathCombatAction::KnifeLight2, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Knife_Light_02_V189.AM_FemaleB_Knife_Light_02_V189")},
        {EIronOathCombatAction::KnifeHeavy, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Knife_Heavy_V189.AM_FemaleB_Knife_Heavy_V189")},
        {EIronOathCombatAction::SwordLight1, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Sword_Light_01_V189.AM_FemaleB_Sword_Light_01_V189")},
        {EIronOathCombatAction::SwordLight2, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Sword_Light_02_V189.AM_FemaleB_Sword_Light_02_V189")},
        {EIronOathCombatAction::SwordHeavy, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Sword_Heavy_V189.AM_FemaleB_Sword_Heavy_V189")},
        {EIronOathCombatAction::AxeLight, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Axe_Light_V189.AM_FemaleB_Axe_Light_V189")},
        {EIronOathCombatAction::AxeHeavy, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Axe_Heavy_V189.AM_FemaleB_Axe_Heavy_V189")},
        {EIronOathCombatAction::AxeChopWood, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Axe_Chop_Wood_V189.AM_FemaleB_Axe_Chop_Wood_V189")},
        {EIronOathCombatAction::PickaxeMine, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Pickaxe_Mine_V189.AM_FemaleB_Pickaxe_Mine_V189")},
        {EIronOathCombatAction::PickaxeCombat, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Pickaxe_Combat_V189.AM_FemaleB_Pickaxe_Combat_V189")},
        {EIronOathCombatAction::SpearThrust1, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Spear_Thrust_01_V189.AM_FemaleB_Spear_Thrust_01_V189")},
        {EIronOathCombatAction::SpearThrust2, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Spear_Thrust_02_V189.AM_FemaleB_Spear_Thrust_02_V189")},
        {EIronOathCombatAction::SpearHeavyThrust, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Spear_Heavy_Thrust_V189.AM_FemaleB_Spear_Heavy_Thrust_V189")},
        {EIronOathCombatAction::SpearSweep, TEXT("/Game/IronOath/Characters/Female/Animations/CombatToolsV189/AM_FemaleB_Spear_Sweep_V189.AM_FemaleB_Spear_Sweep_V189")}
    };
    for (const FEntry& E : Entries)
    {
        if (ActionMontages.Contains(E.A) && ActionMontages[E.A]) continue;
        if (UAnimMontage* M=LoadObject<UAnimMontage>(nullptr,E.Path)) ActionMontages.Add(E.A,M);
    }
}

void UIronOathCombatComboComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    RequestCooldownRemaining=FMath::Max(0.f,RequestCooldownRemaining-DeltaTime);
    if (!BoundTraceComponent && bAutoBindWeaponTrace) BindTraceIfAvailable();

    if (bPendingAttack)
    {
        PendingTimeRemaining-=FMath::Max(0.f,DeltaTime);
        if (PendingTimeRemaining<=0.f)
        {
            bPendingAttack=false; PendingAction=EIronOathCombatAction::None;
        }
        else TryConsumePending();
    }

    UIronOathFemaleBAnimInstance* Anim=GetIronOathAnimInstance();
    if (Anim && Anim->bCombatActionActive && ActiveMontage.IsValid() && !Anim->Montage_IsPlaying(ActiveMontage.Get()))
    {
        const EIronOathCombatAction Finished=Anim->ActiveCombatAction;
        const int32 FinishedIndex=Anim->CombatComboIndex;
        Anim->EndCombatAction(false);
        ActiveMontage.Reset();
        OnActionEnded.Broadcast(Finished,FinishedIndex);
    }
}
