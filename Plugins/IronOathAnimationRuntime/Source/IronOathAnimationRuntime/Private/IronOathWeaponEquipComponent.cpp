#include "IronOathWeaponEquipComponent.h"
#include "IronOathWeaponTraceComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#if ENABLE_DRAW_DEBUG && !UE_BUILD_SHIPPING
#include "DrawDebugHelpers.h"
#endif

namespace
{
FIOFingerCurlProfile BlendFingerProfiles(const FIOFingerCurlProfile& A, const FIOFingerCurlProfile& B, float Alpha)
{
    FIOFingerCurlProfile R;
    R.ThumbCurl=FMath::Lerp(A.ThumbCurl,B.ThumbCurl,Alpha);
    R.ThumbOpposition=FMath::Lerp(A.ThumbOpposition,B.ThumbOpposition,Alpha);
    R.IndexCurl=FMath::Lerp(A.IndexCurl,B.IndexCurl,Alpha);
    R.MiddleCurl=FMath::Lerp(A.MiddleCurl,B.MiddleCurl,Alpha);
    R.RingCurl=FMath::Lerp(A.RingCurl,B.RingCurl,Alpha);
    R.PinkyCurl=FMath::Lerp(A.PinkyCurl,B.PinkyCurl,Alpha);
    return R;
}
FIOFingerCurlProfile InterpFingerProfiles(const FIOFingerCurlProfile& Current, const FIOFingerCurlProfile& Target, float DeltaTime, float Speed)
{
    FIOFingerCurlProfile R;
    R.ThumbCurl=FMath::FInterpTo(Current.ThumbCurl,Target.ThumbCurl,DeltaTime,Speed);
    R.ThumbOpposition=FMath::FInterpTo(Current.ThumbOpposition,Target.ThumbOpposition,DeltaTime,Speed);
    R.IndexCurl=FMath::FInterpTo(Current.IndexCurl,Target.IndexCurl,DeltaTime,Speed);
    R.MiddleCurl=FMath::FInterpTo(Current.MiddleCurl,Target.MiddleCurl,DeltaTime,Speed);
    R.RingCurl=FMath::FInterpTo(Current.RingCurl,Target.RingCurl,DeltaTime,Speed);
    R.PinkyCurl=FMath::FInterpTo(Current.PinkyCurl,Target.PinkyCurl,DeltaTime,Speed);
    return R;
}
}

UIronOathWeaponEquipComponent::UIronOathWeaponEquipComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
}

void UIronOathWeaponEquipComponent::BeginPlay()
{
    Super::BeginPlay();
    if (ActiveWeaponIndex == INDEX_NONE && ActiveWeaponProfile)
    {
        const int32 Found = EquippedWeaponProfiles.IndexOfByKey(ActiveWeaponProfile);
        if (Found != INDEX_NONE) ActiveWeaponIndex = Found;
    }
    if (ActiveWeaponIndex != INDEX_NONE) ActivateWeaponIndex(ActiveWeaponIndex);
    else if (ActiveWeaponProfile)
    {
        GripInterpSpeed=ActiveWeaponProfile->Profile.GripProfile.GripInterpSpeed;
        HandSocket=ActiveWeaponProfile->Profile.ActiveHandSocket;
        StorageSocket=ActiveWeaponProfile->Profile.StoredSocket;
        StoredWeaponRelativeTransform=ActiveWeaponProfile->Profile.StoredTransform;
    }
    if (bAutoFindComponents) AutoFindEquipmentComponents();
    if (CharacterMesh && ScabbardComponent) AttachScabbardToHip();
}

void UIronOathWeaponEquipComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    const float Target=(GripPhase==EIOWeaponGripPhase::Grip)?1.0f:(GripPhase==EIOWeaponGripPhase::Contact?0.35f:0.0f);
    GripAlpha=FMath::FInterpTo(GripAlpha,Target,DeltaTime,FMath::Max(GripInterpSpeed,0.01f));
    UpdateGripPose(DeltaTime);
#if ENABLE_DRAW_DEBUG && !UE_BUILD_SHIPPING
    if (bEnableWeaponDebugDraw && IsValid(CharacterMesh))
    {
        const FVector TextAt=CharacterMesh->GetComponentLocation()+FVector(0,0,60);
        DrawDebugString(GetWorld(),TextAt,FString::Printf(TEXT("Weapon: %s | State: %d | Grip: %.2f"),*GetActiveProfileName().ToString(),static_cast<int32>(CarryState),GripAlpha),nullptr,FColor::White,0.0f,true);
        const FTransform Stored=CharacterMesh->GetSocketTransform(GetResolvedStorageSocket());
        const FTransform Active=CharacterMesh->GetSocketTransform(GetResolvedHandSocket());
        DrawDebugCoordinateSystem(GetWorld(),Stored.GetLocation(),Stored.Rotator(),18.0f,false,0.0f,0,1.0f);
        DrawDebugCoordinateSystem(GetWorld(),Active.GetLocation(),Active.Rotator(),18.0f,false,0.0f,0,1.0f);
        if (IsValid(WeaponComponent) && ActiveWeaponProfile)
        {
            const FTransform Grip=ActiveWeaponProfile->Profile.GripProfile.PalmGripOffset*WeaponComponent->GetComponentTransform();
            DrawDebugCoordinateSystem(GetWorld(),Grip.GetLocation(),Grip.Rotator(),12.0f,false,0.0f,0,1.0f);
            if (ActiveWeaponProfile->Profile.bEnableSupportHandIK)
            {
                const FTransform Support=GetSupportHandIKWorldTransform();
                DrawDebugCoordinateSystem(GetWorld(),Support.GetLocation(),Support.Rotator(),12.0f,false,0.0f,0,1.0f);
            }
        }
    }
#endif
}

void UIronOathWeaponEquipComponent::UpdateGripPose(float DeltaTime)
{
    if (!ActiveWeaponProfile) return;
    const FIOWeaponGripProfile& P=ActiveWeaponProfile->Profile.GripProfile;
    const float A=FMath::Clamp(GripAlpha*P.GripStrength,0.0f,1.0f);
    RightHandPose=InterpFingerProfiles(RightHandPose,BlendFingerProfiles(P.OpenPose,P.RightHand,A),DeltaTime,GripInterpSpeed);
    LeftHandPose=InterpFingerProfiles(LeftHandPose,BlendFingerProfiles(P.OpenPose,P.LeftHand,A),DeltaTime,GripInterpSpeed);
}

FName UIronOathWeaponEquipComponent::GetResolvedHandSocket() const { return ActiveWeaponProfile?ActiveWeaponProfile->Profile.ActiveHandSocket:HandSocket; }
FName UIronOathWeaponEquipComponent::GetResolvedStorageSocket() const { return ActiveWeaponProfile?ActiveWeaponProfile->Profile.StoredSocket:StorageSocket; }
FTransform UIronOathWeaponEquipComponent::GetResolvedStoredTransform() const { return ActiveWeaponProfile?ActiveWeaponProfile->Profile.StoredTransform:StoredWeaponRelativeTransform; }
FName UIronOathWeaponEquipComponent::GetActiveProfileName() const { return ActiveWeaponProfile?ActiveWeaponProfile->GetFName():NAME_None; }

FTransform UIronOathWeaponEquipComponent::GetSupportHandIKWorldTransform() const
{
    if (!ActiveWeaponProfile || !CharacterMesh) return FTransform::Identity;
    return ActiveWeaponProfile->Profile.SupportHandIKTarget*CharacterMesh->GetComponentTransform();
}

USceneComponent* UIronOathWeaponEquipComponent::FindTaggedSceneComponent(FName Tag) const
{
    AActor* Owner=GetOwner(); if(!Owner||Tag.IsNone()) return nullptr;
    TArray<USceneComponent*> Components; Owner->GetComponents<USceneComponent>(Components);
    for(USceneComponent* Comp:Components) if(IsValid(Comp)&&Comp->ComponentHasTag(Tag)) return Comp;
    return nullptr;
}

bool UIronOathWeaponEquipComponent::RegisterEquippedWeapon(UIOWeaponAttachmentProfile* Profile,USceneComponent* Weapon,USceneComponent* Holder)
{
    if(!Profile||!IsValid(Weapon)) return false;
    const int32 Index=EquippedWeaponProfiles.Add(Profile);
    EquippedWeaponComponents.Add(Weapon);
    EquippedHolderComponents.Add(Holder);
    if(ActiveWeaponIndex==INDEX_NONE) return ActivateWeaponIndex(Index);
    return true;
}

bool UIronOathWeaponEquipComponent::ActivateWeaponIndex(int32 Index)
{
    if(!EquippedWeaponProfiles.IsValidIndex(Index)||!EquippedWeaponComponents.IsValidIndex(Index)||!EquippedHolderComponents.IsValidIndex(Index)) return false;
    ActiveWeaponIndex=Index;
    ActiveWeaponProfile=EquippedWeaponProfiles[Index];
    WeaponComponent=EquippedWeaponComponents[Index];
    ScabbardComponent=EquippedHolderComponents[Index];
    if(!ActiveWeaponProfile||!IsValid(WeaponComponent)) return false;
    HandSocket=ActiveWeaponProfile->Profile.ActiveHandSocket;
    StorageSocket=ActiveWeaponProfile->Profile.StoredSocket;
    StoredWeaponRelativeTransform=ActiveWeaponProfile->Profile.StoredTransform;
    GripInterpSpeed=ActiveWeaponProfile->Profile.GripProfile.GripInterpSpeed;
    if(CharacterMesh&&ActiveWeaponProfile->Profile.bHasHolder&&IsValid(ScabbardComponent)) AttachScabbardToHip();
    return true;
}

bool UIronOathWeaponEquipComponent::SwitchToWeapon(int32 InventoryIndex)
{
    if(InventoryIndex==ActiveWeaponIndex||!EquippedWeaponProfiles.IsValidIndex(InventoryIndex)) return false;
    PendingWeaponIndex=InventoryIndex;
    if(CarryState==EIronOathWeaponCarryState::InHand)
    {
        if(!BeginSheath()) { PendingWeaponIndex=INDEX_NONE; return false; }
        OnWeaponNotifyEvent.Broadcast(TEXT("PlaySheath"),GripAlpha);
        return true;
    }
    if(CarryState==EIronOathWeaponCarryState::Stored)
    {
        if(!ActivateWeaponIndex(InventoryIndex)||!BeginDraw()) { PendingWeaponIndex=INDEX_NONE; return false; }
        return true;
    }
    PendingWeaponIndex=INDEX_NONE;
    return false;
}

bool UIronOathWeaponEquipComponent::AutoFindEquipmentComponents()
{
    AActor* Owner=GetOwner(); if(!Owner) return false;
    if(!CharacterMesh)
    {
        TArray<USkeletalMeshComponent*> Meshes; Owner->GetComponents<USkeletalMeshComponent>(Meshes);
        for(USkeletalMeshComponent* Mesh:Meshes)
            if(IsValid(Mesh)&&Mesh->DoesSocketExist(GetResolvedHandSocket())&&Mesh->DoesSocketExist(GetResolvedStorageSocket())) {CharacterMesh=Mesh;break;}
    }
    if(!WeaponComponent)
    {
        const FName Tag=ActiveWeaponProfile&&!ActiveWeaponProfile->Profile.WeaponId.IsNone()?ActiveWeaponProfile->Profile.WeaponId:WeaponComponentTag;
        WeaponComponent=FindTaggedSceneComponent(Tag); if(!WeaponComponent) WeaponComponent=FindTaggedSceneComponent(WeaponComponentTag);
    }
    if(!ScabbardComponent)
    {
        const FName Tag=ActiveWeaponProfile?ActiveWeaponProfile->Profile.HolderComponentTag:ScabbardComponentTag;
        ScabbardComponent=FindTaggedSceneComponent(Tag.IsNone()?ScabbardComponentTag:Tag);
    }
    const bool bHolderRequired=!ActiveWeaponProfile||ActiveWeaponProfile->Profile.bHasHolder;
    return IsValid(CharacterMesh)&&IsValid(WeaponComponent)&&(!bHolderRequired||IsValid(ScabbardComponent));
}

void UIronOathWeaponEquipComponent::ConfigureEquipment(USkeletalMeshComponent* InCharacterMesh,USceneComponent* InWeapon,USceneComponent* InScabbard)
{
    CharacterMesh=InCharacterMesh; WeaponComponent=InWeapon; ScabbardComponent=InScabbard;
}

void UIronOathWeaponEquipComponent::RequestProfileAnimation(bool bDraw)
{
    UAnimSequenceBase* Sequence = nullptr;
    if (ActiveWeaponProfile)
        Sequence = bDraw ? ActiveWeaponProfile->Profile.DrawAnimation : ActiveWeaponProfile->Profile.SheathAnimation;
    UAnimMontage* Montage = Cast<UAnimMontage>(Sequence);
    if (Montage && CharacterMesh && CharacterMesh->GetAnimInstance())
    {
        CharacterMesh->GetAnimInstance()->Montage_Play(Montage, 1.0f);
        return;
    }
    OnWeaponNotifyEvent.Broadcast(bDraw ? TEXT("PlayDraw") : TEXT("PlaySheath"), GripAlpha);
}

void UIronOathWeaponEquipComponent::SetCarryState(EIronOathWeaponCarryState NewState)
{
    if(CarryState==NewState) return;
    CarryState=NewState; OnCarryStateChanged.Broadcast(CarryState);
}

void UIronOathWeaponEquipComponent::SetGripPhase(EIOWeaponGripPhase NewPhase) { GripPhase=NewPhase; }

void UIronOathWeaponEquipComponent::DispatchWeaponNotify(FName EventName)
{
    if(EventName==TEXT("GripContact")) SetGripPhase(EIOWeaponGripPhase::Contact);
    else if(EventName==TEXT("GripClosed")) SetGripPhase(EIOWeaponGripPhase::Grip);
    else if(EventName==TEXT("GripRelease")) SetGripPhase(EIOWeaponGripPhase::Release);
    OnWeaponNotifyEvent.Broadcast(EventName,GripAlpha);
}

bool UIronOathWeaponEquipComponent::AttachScabbardToHip()
{
    if(!IsValid(CharacterMesh)||!IsValid(ScabbardComponent)) return false;
    const FName Socket=ActiveWeaponProfile?ActiveWeaponProfile->Profile.HolderSocket:GetResolvedStorageSocket();
    if(!CharacterMesh->DoesSocketExist(Socket)) return false;
    if(!ScabbardComponent->AttachToComponent(CharacterMesh,FAttachmentTransformRules::SnapToTargetNotIncludingScale,Socket)) return false;
    ScabbardComponent->SetRelativeTransform(ActiveWeaponProfile?ActiveWeaponProfile->Profile.HolderTransform:ScabbardRelativeTransform);
    return true;
}

bool UIronOathWeaponEquipComponent::AttachWeaponToHand()
{
    if(!IsValid(CharacterMesh)||!IsValid(WeaponComponent)||!CharacterMesh->DoesSocketExist(GetResolvedHandSocket())) return false;
    if(!WeaponComponent->AttachToComponent(CharacterMesh,FAttachmentTransformRules::SnapToTargetNotIncludingScale,GetResolvedHandSocket())) return false;
    if(ActiveWeaponProfile)
    {
        const FIOWeaponGripProfile& G=ActiveWeaponProfile->Profile.GripProfile;
        WeaponComponent->SetRelativeTransform(ActiveWeaponProfile->Profile.HandGripTransform*G.PalmGripOffset*G.CharacterGripCorrection*FTransform(G.WristRotation,FVector::ZeroVector));
    }
    SetCarryState(EIronOathWeaponCarryState::InHand);
    SetGripPhase(EIOWeaponGripPhase::Contact);
    if(AActor* Owner=GetOwner()) if(UIronOathWeaponTraceComponent* Trace=Owner->FindComponentByClass<UIronOathWeaponTraceComponent>())
        Trace->SetWeaponSource(WeaponComponent,TEXT("Trace_Base"),TEXT("Trace_Tip"));
    PendingWeaponIndex=INDEX_NONE;
    return true;
}

bool UIronOathWeaponEquipComponent::AttachWeaponToStorage()
{
    if(!IsValid(CharacterMesh)||!IsValid(WeaponComponent)||!CharacterMesh->DoesSocketExist(GetResolvedStorageSocket())) return false;
    if(AActor* Owner=GetOwner()) if(UIronOathWeaponTraceComponent* Trace=Owner->FindComponentByClass<UIronOathWeaponTraceComponent>())
    {Trace->EndWeaponTrace();Trace->ClearWeaponSource();}
    if(!WeaponComponent->AttachToComponent(CharacterMesh,FAttachmentTransformRules::SnapToTargetNotIncludingScale,GetResolvedStorageSocket())) return false;
    WeaponComponent->SetRelativeTransform(GetResolvedStoredTransform());
    SetGripPhase(EIOWeaponGripPhase::Open); SetCarryState(EIronOathWeaponCarryState::Stored);
    if(PendingWeaponIndex!=INDEX_NONE)
    {
        const int32 Next=PendingWeaponIndex;
        if(ActivateWeaponIndex(Next)&&BeginDraw()) {}
        else PendingWeaponIndex=INDEX_NONE;
    }
    return true;
}

bool UIronOathWeaponEquipComponent::BeginDraw()
{
    if(!AutoFindEquipmentComponents()||CarryState!=EIronOathWeaponCarryState::Stored) return false;
    SetGripPhase(EIOWeaponGripPhase::Open); SetCarryState(EIronOathWeaponCarryState::Drawing);
    RequestProfileAnimation(true);
    return true;
}

bool UIronOathWeaponEquipComponent::BeginSheath()
{
    if(!AutoFindEquipmentComponents()||CarryState!=EIronOathWeaponCarryState::InHand) return false;
    SetGripPhase(EIOWeaponGripPhase::Release); SetCarryState(EIronOathWeaponCarryState::Sheathing);
    RequestProfileAnimation(false);
    return true;
}
