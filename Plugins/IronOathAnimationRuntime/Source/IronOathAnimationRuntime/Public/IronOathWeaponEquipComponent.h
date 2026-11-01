#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IOWeaponProfiles.h"
#include "IronOathWeaponEquipComponent.generated.h"

class USceneComponent;
class USkeletalMeshComponent;

UENUM(BlueprintType)
enum class EIronOathWeaponCarryState : uint8 { Stored, Drawing, InHand, Sheathing };

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathWeaponCarryStateChanged, EIronOathWeaponCarryState, NewState);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathWeaponNotifyEvent, FName, EventName, float, GripAlpha);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathWeaponEquipComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathWeaponEquipComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") TObjectPtr<UIOWeaponAttachmentProfile> ActiveWeaponProfile = nullptr;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") TArray<TObjectPtr<UIOWeaponAttachmentProfile>> EquippedWeaponProfiles;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") TArray<TObjectPtr<USceneComponent>> EquippedWeaponComponents;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") TArray<TObjectPtr<USceneComponent>> EquippedHolderComponents;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") int32 ActiveWeaponIndex = INDEX_NONE;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") int32 PendingWeaponIndex = INDEX_NONE;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FName HandSocket = TEXT("SCK_Hand_R_Primary");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FName StorageSocket = TEXT("SCK_Hip_L_Weapon");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FName WeaponComponentTag = TEXT("IronOathJianWeapon");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FName ScabbardComponentTag = TEXT("IronOathJianScabbard");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FTransform StoredWeaponRelativeTransform = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") FTransform ScabbardRelativeTransform = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") bool bAutoFindComponents = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip|Grip") EIOWeaponGripPhase GripPhase = EIOWeaponGripPhase::Open;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip|Grip", meta=(ClampMin="0.01")) float GripInterpSpeed = 5.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip|Debug") bool bEnableWeaponDebugDraw = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip|Grip") float GripAlpha = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip|Grip") FIOFingerCurlProfile RightHandPose;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip|Grip") FIOFingerCurlProfile LeftHandPose;

    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") TObjectPtr<USkeletalMeshComponent> CharacterMesh = nullptr;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") TObjectPtr<USceneComponent> WeaponComponent = nullptr;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") TObjectPtr<USceneComponent> ScabbardComponent = nullptr;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|WeaponEquip") EIronOathWeaponCarryState CarryState = EIronOathWeaponCarryState::Stored;
    UPROPERTY(BlueprintAssignable, Category="IronOath|WeaponEquip") FIronOathWeaponCarryStateChanged OnCarryStateChanged;
    UPROPERTY(BlueprintAssignable, Category="IronOath|WeaponEquip") FIronOathWeaponNotifyEvent OnWeaponNotifyEvent;

    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool AutoFindEquipmentComponents();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") void ConfigureEquipment(USkeletalMeshComponent* InCharacterMesh, USceneComponent* InWeapon, USceneComponent* InScabbard);
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool RegisterEquippedWeapon(UIOWeaponAttachmentProfile* Profile, USceneComponent* Weapon, USceneComponent* Holder);
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool SwitchToWeapon(int32 InventoryIndex);
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool AttachScabbardToHip();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool AttachWeaponToHand();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool AttachWeaponToStorage();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool BeginDraw();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") bool BeginSheath();
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip|Grip") void SetGripPhase(EIOWeaponGripPhase NewPhase);
    UFUNCTION(BlueprintCallable, Category="IronOath|WeaponEquip") void DispatchWeaponNotify(FName EventName);
    UFUNCTION(BlueprintPure, Category="IronOath|WeaponEquip") FTransform GetSupportHandIKWorldTransform() const;
    UFUNCTION(BlueprintPure, Category="IronOath|WeaponEquip") bool IsWeaponInHand() const { return CarryState == EIronOathWeaponCarryState::InHand; }
    UFUNCTION(BlueprintPure, Category="IronOath|WeaponEquip") FName GetActiveProfileName() const;

private:
    void SetCarryState(EIronOathWeaponCarryState NewState);
    bool ActivateWeaponIndex(int32 Index);
    void RequestProfileAnimation(bool bDraw);
    void UpdateGripPose(float DeltaTime);
    USceneComponent* FindTaggedSceneComponent(FName Tag) const;
    FName GetResolvedHandSocket() const;
    FName GetResolvedStorageSocket() const;
    FTransform GetResolvedStoredTransform() const;
};
