#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "IOCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UIOInventoryComponent;
class UIOHealthStaminaComponent;
class UIOProgressionComponent;
class UIOInteractionComponent;
class UIOBuildingPlacementComponent;
class AIOJianWeaponActor;

UCLASS()
class IRONOATH_API AIOCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    AIOCharacter();

    virtual void Tick(float DeltaSeconds) override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
    virtual void BeginPlay() override;

    UFUNCTION(BlueprintCallable) void ToggleCameraMode();
    UFUNCTION(BlueprintCallable) void QuickSave();
    UFUNCTION(BlueprintCallable) void QuickLoad();

    UFUNCTION(Server, Reliable) void ServerSetSprinting(bool bNewSprinting);
    UFUNCTION(Server, Reliable) void ServerInteract();
    UFUNCTION(Server, Reliable) void ServerLightAttack();
    UFUNCTION(Server, Reliable) void ServerHeavyAttack();
    UFUNCTION(Server, Reliable) void ServerLungeAttack();
    UFUNCTION(Server, Reliable) void ServerParry();
    UFUNCTION(Server, Reliable) void ServerQuickLoad();

    UFUNCTION(BlueprintPure) bool IsFirstPerson() const { return bFirstPerson; }

protected:
    void MoveForward(float Value);
    void MoveRight(float Value);
    void StartSprint();
    void StopSprint();
    void StartCrouch();
    void StopCrouch();
    void Interact();
    void LightAttack();
    void HeavyAttack();
    void LungeAttack();
    void Parry();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<USpringArmComponent> CameraBoom;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UCameraComponent> ThirdPersonCamera;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UCameraComponent> FirstPersonCamera;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UIOInventoryComponent> Inventory;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UIOHealthStaminaComponent> Vitals;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UIOProgressionComponent> Progression;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UIOInteractionComponent> Interaction;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UIOBuildingPlacementComponent> BuildingPlacement;

    UPROPERTY(EditDefaultsOnly, Category="IronOath|Movement") float WalkSpeed = 420.f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Movement") float SprintSpeed = 650.f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Movement") float SprintStaminaPerSecond = 10.f;

    UPROPERTY(EditDefaultsOnly, Category="IronOath|Equipment")
    TSubclassOf<AIOJianWeaponActor> JianClass;

    UPROPERTY(Replicated, VisibleAnywhere, Category="IronOath|Equipment")
    TObjectPtr<AIOJianWeaponActor> EquippedJian;

    UPROPERTY(VisibleAnywhere) bool bFirstPerson = false;

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

private:
    bool bSprinting = false;
    static const FString SaveSlotName;
};
