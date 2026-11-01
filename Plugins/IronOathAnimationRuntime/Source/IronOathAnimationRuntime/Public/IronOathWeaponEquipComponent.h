#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathWeaponEquipComponent.generated.h"

class USceneComponent;
class USkeletalMeshComponent;

UENUM(BlueprintType)
enum class EIronOathWeaponCarryState : uint8
{
    Stored,
    Drawing,
    InHand,
    Sheathing
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathWeaponCarryStateChanged, EIronOathWeaponCarryState, NewState);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathWeaponEquipComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathWeaponEquipComponent();
    virtual void BeginPlay() override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FName HandSocket = TEXT("SCK_Hand_R_Primary");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FName StorageSocket = TEXT("SCK_Hip_L_Weapon");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FName WeaponComponentTag = TEXT("IronOathJianWeapon");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FName ScabbardComponentTag = TEXT("IronOathJianScabbard");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FTransform StoredWeaponRelativeTransform = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FTransform ScabbardRelativeTransform = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") bool bAutoFindComponents = true;

    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") TObjectPtr<USkeletalMeshComponent> CharacterMesh = nullptr;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") TObjectPtr<USceneComponent> WeaponComponent = nullptr;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") TObjectPtr<USceneComponent> ScabbardComponent = nullptr;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") EIronOathWeaponCarryState CarryState = EIronOathWeaponCarryState::Stored;

    UPROPERTY(BlueprintAssignable, Category="IronOath|WeaponEquip") FIronOathWeaponCarryStateChanged OnCarryStateChanged;

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool AutoFindEquipmentComponents();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") void ConfigureEquipment(USkeletalMeshComponent* InCharacterMesh, USceneComponent* InWeapon, USceneComponent* InScabbard);
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool AttachScabbardToHip();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool AttachWeaponToHand();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool AttachWeaponToStorage();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool BeginDraw();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool BeginSheath();
    UFUNCTION(BlueprintPure, Category="IronOath|WeaponEquip") bool IsWeaponInHand() const { return CarryState == EIronOathWeaponCarryState::InHand; }

private:
    void SetCarryState(EIronOathWeaponCarryState NewState);
    USceneComponent* FindTaggedSceneComponent(FName Tag) const;
};
