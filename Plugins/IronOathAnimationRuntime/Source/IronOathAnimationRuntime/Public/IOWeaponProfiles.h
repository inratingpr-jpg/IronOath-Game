#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "IOWeaponProfiles.generated.h"

class UAnimSequenceBase;

UENUM(BlueprintType)
enum class EIOWeaponType : uint8 { Sword, Dagger, Axe, Spear, Polearm, Bow, Staff, Other };

UENUM(BlueprintType)
enum class EIOWeaponHand : uint8 { Right, Left };

UENUM(BlueprintType)
enum class EIOWeaponGripPhase : uint8 { Open, Contact, Grip, Release };

UENUM(BlueprintType)
enum class EIOWeaponEquipMode : uint8 { OneHanded, TwoHanded };

USTRUCT(BlueprintType)
struct IRONOATHANIMATIONRUNTIME_API FIOFingerCurlProfile
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip", meta=(ClampMin="0.0", ClampMax="1.0")) float ThumbCurl = 0.35f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip", meta=(ClampMin="0.0", ClampMax="1.0")) float ThumbOpposition = 0.5f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip", meta=(ClampMin="0.0", ClampMax="1.0")) float IndexCurl = 0.45f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip", meta=(ClampMin="0.0", ClampMax="1.0")) float MiddleCurl = 0.55f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip", meta=(ClampMin="0.0", ClampMax="1.0")) float RingCurl = 0.6f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip", meta=(ClampMin="0.0", ClampMax="1.0")) float PinkyCurl = 0.6f;
};

USTRUCT(BlueprintType)
struct IRONOATHANIMATIONRUNTIME_API FIOWeaponGripProfile
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip") FTransform PalmGripOffset = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip") FRotator WristRotation = FRotator::ZeroRotator;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip") FIOFingerCurlProfile RightHand;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip") FIOFingerCurlProfile LeftHand;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip") FIOFingerCurlProfile OpenPose;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip", meta=(ClampMin="0.01")) float GripInterpSpeed = 5.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip", meta=(ClampMin="0.0", ClampMax="1.0")) float GripStrength = 1.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Grip") FTransform CharacterGripCorrection = FTransform::Identity;
};

USTRUCT(BlueprintType)
struct IRONOATHANIMATIONRUNTIME_API FIOWeaponAttachmentProfile
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FName WeaponId;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") EIOWeaponType WeaponType = EIOWeaponType::Other;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FName StoredSocket = TEXT("SCK_Hip_L_Weapon");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FName ActiveHandSocket = TEXT("SCK_Hand_R_Primary");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FTransform StoredTransform = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FTransform HandGripTransform = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") EIOWeaponHand DrawHand = EIOWeaponHand::Right;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") EIOWeaponHand SupportHand = EIOWeaponHand::Left;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") bool bHasHolder = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FName HolderComponentTag = NAME_None;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FName HolderSocket = TEXT("SCK_Hip_L_Weapon");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FTransform HolderTransform = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") TObjectPtr<UAnimSequenceBase> DrawAnimation = nullptr;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") TObjectPtr<UAnimSequenceBase> SheathAnimation = nullptr;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") EIOWeaponEquipMode EquipMode = EIOWeaponEquipMode::OneHanded;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") bool bEnableSupportHandIK = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FTransform SupportHandIKTarget = FTransform::Identity;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") TArray<FName> AllowedStances;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Attachment") FIOWeaponGripProfile GripProfile;
};

UCLASS(BlueprintType)
class IRONOATHANIMATIONRUNTIME_API UIOWeaponAttachmentProfile : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="IronOath|Weapon") FIOWeaponAttachmentProfile Profile;
};
