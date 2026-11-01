#include "IOCharacter.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "IOInventoryComponent.h"
#include "IOHealthStaminaComponent.h"
#include "IOProgressionComponent.h"
#include "IOInteractionComponent.h"
#include "IOBuildingPlacementComponent.h"
#include "IOJianWeaponActor.h"
#include "IOGameSave.h"
#include "Kismet/GameplayStatics.h"
#include "Net/UnrealNetwork.h"

const FString AIOCharacter::SaveSlotName = TEXT("IronOath_Autosave_0");

AIOCharacter::AIOCharacter()
{
    PrimaryActorTick.bCanEverTick = true;
    bReplicates = true;

    GetCapsuleComponent()->InitCapsuleSize(42.f, 92.f);

    bUseControllerRotationPitch = false;
    bUseControllerRotationYaw = false;
    bUseControllerRotationRoll = false;

    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->RotationRate = FRotator(0.f, 420.f, 0.f);
    GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
    GetCharacterMovement()->JumpZVelocity = 500.f;
    GetCharacterMovement()->AirControl = 0.25f;

    CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
    CameraBoom->SetupAttachment(RootComponent);
    CameraBoom->TargetArmLength = 420.f;
    CameraBoom->bUsePawnControlRotation = true;

    ThirdPersonCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("ThirdPersonCamera"));
    ThirdPersonCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
    ThirdPersonCamera->bUsePawnControlRotation = false;

    FirstPersonCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPersonCamera"));
    FirstPersonCamera->SetupAttachment(GetMesh(), TEXT("head"));
    FirstPersonCamera->SetRelativeLocation(FVector(10.f, 8.f, 4.f));
    FirstPersonCamera->bUsePawnControlRotation = true;
    FirstPersonCamera->SetActive(false);

    Inventory = CreateDefaultSubobject<UIOInventoryComponent>(TEXT("Inventory"));
    Vitals = CreateDefaultSubobject<UIOHealthStaminaComponent>(TEXT("Vitals"));
    Progression = CreateDefaultSubobject<UIOProgressionComponent>(TEXT("Progression"));
    Interaction = CreateDefaultSubobject<UIOInteractionComponent>(TEXT("Interaction"));
    BuildingPlacement = CreateDefaultSubobject<UIOBuildingPlacementComponent>(TEXT("BuildingPlacement"));
}

void AIOCharacter::BeginPlay()
{
    Super::BeginPlay();

    GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;

    if (HasAuthority())
    {
        UClass* SpawnClass = JianClass ? JianClass.Get() : AIOJianWeaponActor::StaticClass();
        EquippedJian = GetWorld()->SpawnActor<AIOJianWeaponActor>(SpawnClass);
        if (EquippedJian)
        {
            EquippedJian->SetOwner(this);
            EquippedJian->SetInstigator(this);
            EquippedJian->AttachToComponent(
                GetMesh(),
                FAttachmentTransformRules::SnapToTargetNotIncludingScale,
                TEXT("SCK_Hand_R_Primary")
            );
        }
    }
}

void AIOCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);

    if (HasAuthority() && bSprinting)
    {
        if (!Vitals || !Vitals->ConsumeStamina(SprintStaminaPerSecond * DeltaSeconds))
        {
            StopSprint();
        }
    }
}

void AIOCharacter::MoveForward(float Value)
{
    if (!Controller || FMath::IsNearlyZero(Value)) return;
    const FRotator ControlRot = Controller->GetControlRotation();
    const FRotator YawRot(0.f, ControlRot.Yaw, 0.f);
    AddMovementInput(FRotationMatrix(YawRot).GetUnitAxis(EAxis::X), Value);
}

void AIOCharacter::MoveRight(float Value)
{
    if (!Controller || FMath::IsNearlyZero(Value)) return;
    const FRotator ControlRot = Controller->GetControlRotation();
    const FRotator YawRot(0.f, ControlRot.Yaw, 0.f);
    AddMovementInput(FRotationMatrix(YawRot).GetUnitAxis(EAxis::Y), Value);
}

void AIOCharacter::StartSprint()
{
    bSprinting = true;
    GetCharacterMovement()->MaxWalkSpeed = SprintSpeed;
    if (!HasAuthority()) ServerSetSprinting(true);
}

void AIOCharacter::StopSprint()
{
    bSprinting = false;
    GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
    if (!HasAuthority()) ServerSetSprinting(false);
}

void AIOCharacter::ServerSetSprinting_Implementation(bool bNewSprinting)
{
    bSprinting = bNewSprinting;
    GetCharacterMovement()->MaxWalkSpeed = bSprinting ? SprintSpeed : WalkSpeed;
}

void AIOCharacter::StartCrouch()
{
    Crouch();
}

void AIOCharacter::StopCrouch()
{
    UnCrouch();
}

void AIOCharacter::Interact()
{
    if (HasAuthority())
    {
        if (Interaction) Interaction->TryInteract();
    }
    else ServerInteract();
}

void AIOCharacter::ServerInteract_Implementation()
{
    if (Interaction) Interaction->TryInteract();
}

void AIOCharacter::LightAttack()
{
    if (HasAuthority())
    {
        if (EquippedJian) EquippedJian->BeginLightAttack();
    }
    else ServerLightAttack();
}

void AIOCharacter::ServerLightAttack_Implementation()
{
    if (EquippedJian) EquippedJian->BeginLightAttack();
}

void AIOCharacter::HeavyAttack()
{
    if (HasAuthority())
    {
        if (EquippedJian) EquippedJian->BeginHeavyAttack();
    }
    else ServerHeavyAttack();
}

void AIOCharacter::ServerHeavyAttack_Implementation()
{
    if (EquippedJian) EquippedJian->BeginHeavyAttack();
}

void AIOCharacter::LungeAttack()
{
    if (HasAuthority())
    {
        if (EquippedJian) EquippedJian->BeginLungeAttack();
    }
    else ServerLungeAttack();
}

void AIOCharacter::ServerLungeAttack_Implementation()
{
    if (EquippedJian) EquippedJian->BeginLungeAttack();
}

void AIOCharacter::Parry()
{
    if (HasAuthority())
    {
        if (EquippedJian) EquippedJian->BeginParry();
    }
    else ServerParry();
}

void AIOCharacter::ServerParry_Implementation()
{
    if (EquippedJian) EquippedJian->BeginParry();
}

void AIOCharacter::ToggleCameraMode()
{
    bFirstPerson = !bFirstPerson;
    FirstPersonCamera->SetActive(bFirstPerson);
    ThirdPersonCamera->SetActive(!bFirstPerson);
    GetMesh()->SetOwnerNoSee(bFirstPerson);
}

void AIOCharacter::QuickSave()
{
    if (!IsLocallyControlled()) return;

    UIOGameSave* Save = Cast<UIOGameSave>(UGameplayStatics::CreateSaveGameObject(UIOGameSave::StaticClass()));
    if (!Save) return;

    Save->PlayerLocation = GetActorLocation();
    Save->PlayerRotation = GetActorRotation();
    Save->Health = Vitals ? Vitals->GetHealth() : 100.f;
    Save->Stamina = Vitals ? Vitals->GetStamina() : 100.f;
    Save->Level = Progression ? Progression->GetLevel() : 1;
    Save->XP = Progression ? Progression->GetXP() : 0;
    if (Inventory) Save->InventorySlots = Inventory->GetSlots();

    UGameplayStatics::SaveGameToSlot(Save, SaveSlotName, 0);
}

void AIOCharacter::QuickLoad()
{
    if (!HasAuthority())
    {
        ServerQuickLoad();
        return;
    }
    if (!UGameplayStatics::DoesSaveGameExist(SaveSlotName, 0)) return;

    UIOGameSave* Save = Cast<UIOGameSave>(UGameplayStatics::LoadGameFromSlot(SaveSlotName, 0));
    if (!Save) return;

    SetActorLocationAndRotation(Save->PlayerLocation, Save->PlayerRotation, false, nullptr, ETeleportType::TeleportPhysics);
    if (Vitals) Vitals->RestoreState(Save->Health, Save->Stamina);
    if (Progression) Progression->RestoreState(Save->Level, Save->XP);
    if (Inventory) Inventory->RestoreSlots(Save->InventorySlots);
}

void AIOCharacter::ServerQuickLoad_Implementation()
{
    QuickLoad();
}

void AIOCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);

    PlayerInputComponent->BindAxis(TEXT("MoveForward"), this, &AIOCharacter::MoveForward);
    PlayerInputComponent->BindAxis(TEXT("MoveRight"), this, &AIOCharacter::MoveRight);
    PlayerInputComponent->BindAxis(TEXT("Turn"), this, &APawn::AddControllerYawInput);
    PlayerInputComponent->BindAxis(TEXT("LookUp"), this, &APawn::AddControllerPitchInput);

    PlayerInputComponent->BindAction(TEXT("Jump"), IE_Pressed, this, &ACharacter::Jump);
    PlayerInputComponent->BindAction(TEXT("Jump"), IE_Released, this, &ACharacter::StopJumping);
    PlayerInputComponent->BindAction(TEXT("Sprint"), IE_Pressed, this, &AIOCharacter::StartSprint);
    PlayerInputComponent->BindAction(TEXT("Sprint"), IE_Released, this, &AIOCharacter::StopSprint);
    PlayerInputComponent->BindAction(TEXT("Crouch"), IE_Pressed, this, &AIOCharacter::StartCrouch);
    PlayerInputComponent->BindAction(TEXT("Crouch"), IE_Released, this, &AIOCharacter::StopCrouch);
    PlayerInputComponent->BindAction(TEXT("Interact"), IE_Pressed, this, &AIOCharacter::Interact);
    PlayerInputComponent->BindAction(TEXT("ToggleCamera"), IE_Pressed, this, &AIOCharacter::ToggleCameraMode);
    PlayerInputComponent->BindAction(TEXT("LightAttack"), IE_Pressed, this, &AIOCharacter::LightAttack);
    PlayerInputComponent->BindAction(TEXT("HeavyAttack"), IE_Pressed, this, &AIOCharacter::HeavyAttack);
    PlayerInputComponent->BindAction(TEXT("LungeAttack"), IE_Pressed, this, &AIOCharacter::LungeAttack);
    PlayerInputComponent->BindAction(TEXT("Parry"), IE_Pressed, this, &AIOCharacter::Parry);
    PlayerInputComponent->BindAction(TEXT("QuickSave"), IE_Pressed, this, &AIOCharacter::QuickSave);
    PlayerInputComponent->BindAction(TEXT("QuickLoad"), IE_Pressed, this, &AIOCharacter::QuickLoad);
}

void AIOCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AIOCharacter, EquippedJian);
}
