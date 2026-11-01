#include "IronOathWeaponEquipComponent.h"
#include "IronOathWeaponTraceComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"

UIronOathWeaponEquipComponent::UIronOathWeaponEquipComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

void UIronOathWeaponEquipComponent::BeginPlay()
{
    Super::BeginPlay();
    if (bAutoFindComponents) AutoFindEquipmentComponents();
    if (CharacterMesh && ScabbardComponent) AttachScabbardToHip();
}

USceneComponent* UIronOathWeaponEquipComponent::FindTaggedSceneComponent(FName Tag) const
{
    AActor* Owner = GetOwner();
    if (!Owner) return nullptr;
    TArray<USceneComponent*> Components;
    Owner->GetComponents<USceneComponent>(Components);
    for (USceneComponent* Comp : Components)
    {
        if (IsValid(Comp) && Comp->ComponentHasTag(Tag)) return Comp;
    }
    return nullptr;
}

bool UIronOathWeaponEquipComponent::AutoFindEquipmentComponents()
{
    AActor* Owner = GetOwner();
    if (!Owner) return false;
    if (!CharacterMesh)
    {
        TArray<USkeletalMeshComponent*> Meshes;
        Owner->GetComponents<USkeletalMeshComponent>(Meshes);
        for (USkeletalMeshComponent* Mesh : Meshes)
        {
            if (IsValid(Mesh) && Mesh->DoesSocketExist(HandSocket) && Mesh->DoesSocketExist(StorageSocket)) { CharacterMesh = Mesh; break; }
        }
    }
    if (!WeaponComponent) WeaponComponent = FindTaggedSceneComponent(WeaponComponentTag);
    if (!ScabbardComponent) ScabbardComponent = FindTaggedSceneComponent(ScabbardComponentTag);
    return IsValid(CharacterMesh) && IsValid(WeaponComponent) && IsValid(ScabbardComponent);
}

void UIronOathWeaponEquipComponent::ConfigureEquipment(USkeletalMeshComponent* InCharacterMesh, USceneComponent* InWeapon, USceneComponent* InScabbard)
{
    CharacterMesh = InCharacterMesh; WeaponComponent = InWeapon; ScabbardComponent = InScabbard;
}

void UIronOathWeaponEquipComponent::SetCarryState(EIronOathWeaponCarryState NewState)
{
    if (CarryState == NewState) return;
    CarryState = NewState;
    OnCarryStateChanged.Broadcast(CarryState);
}

bool UIronOathWeaponEquipComponent::AttachScabbardToHip()
{
    if (!IsValid(CharacterMesh) || !IsValid(ScabbardComponent) || !CharacterMesh->DoesSocketExist(StorageSocket)) return false;
    if (!ScabbardComponent->AttachToComponent(CharacterMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, StorageSocket)) return false;
    ScabbardComponent->SetRelativeTransform(ScabbardRelativeTransform);
    return true;
}

bool UIronOathWeaponEquipComponent::AttachWeaponToHand()
{
    if (!IsValid(CharacterMesh) || !IsValid(WeaponComponent) || !CharacterMesh->DoesSocketExist(HandSocket)) return false;
    if (!WeaponComponent->AttachToComponent(CharacterMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, HandSocket)) return false;
    SetCarryState(EIronOathWeaponCarryState::InHand);
    if (AActor* Owner = GetOwner())
    {
        if (UIronOathWeaponTraceComponent* Trace = Owner->FindComponentByClass<UIronOathWeaponTraceComponent>())
            Trace->SetWeaponSource(WeaponComponent, TEXT("Trace_Base"), TEXT("Trace_Tip"));
    }
    return true;
}

bool UIronOathWeaponEquipComponent::AttachWeaponToStorage()
{
    if (!IsValid(CharacterMesh) || !IsValid(WeaponComponent) || !CharacterMesh->DoesSocketExist(StorageSocket)) return false;
    if (AActor* Owner = GetOwner())
    {
        if (UIronOathWeaponTraceComponent* Trace = Owner->FindComponentByClass<UIronOathWeaponTraceComponent>()) { Trace->EndWeaponTrace(); Trace->ClearWeaponSource(); }
    }
    if (!WeaponComponent->AttachToComponent(CharacterMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, StorageSocket)) return false;
    WeaponComponent->SetRelativeTransform(StoredWeaponRelativeTransform);
    SetCarryState(EIronOathWeaponCarryState::Stored);
    return true;
}

bool UIronOathWeaponEquipComponent::BeginDraw()
{
    if (!AutoFindEquipmentComponents()) return false;
    if (CarryState != EIronOathWeaponCarryState::Stored) return false;
    SetCarryState(EIronOathWeaponCarryState::Drawing); return true;
}

bool UIronOathWeaponEquipComponent::BeginSheath()
{
    if (!AutoFindEquipmentComponents()) return false;
    if (CarryState != EIronOathWeaponCarryState::InHand) return false;
    SetCarryState(EIronOathWeaponCarryState::Sheathing); return true;
}
