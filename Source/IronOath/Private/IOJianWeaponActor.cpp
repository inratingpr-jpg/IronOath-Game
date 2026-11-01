#include "IOJianWeaponActor.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "TimerManager.h"

AIOJianWeaponActor::AIOJianWeaponActor()
{
    PrimaryActorTick.bCanEverTick = true;
    bReplicates = true;
    SetReplicateMovement(true);

    WeaponMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("WeaponMesh"));
    SetRootComponent(WeaponMesh);
    WeaponMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void AIOJianWeaponActor::BeginPlay()
{
    Super::BeginPlay();
    PreviousBase = GetTraceBase();
    PreviousTip = GetTraceTip();
}

FVector AIOJianWeaponActor::GetTraceBase() const
{
    if (WeaponMesh && WeaponMesh->DoesSocketExist(TEXT("Trace_Base")))
    {
        return WeaponMesh->GetSocketLocation(TEXT("Trace_Base"));
    }
    return GetActorLocation() + GetActorForwardVector() * 12.f;
}

FVector AIOJianWeaponActor::GetTraceTip() const
{
    if (WeaponMesh && WeaponMesh->DoesSocketExist(TEXT("Trace_Tip")))
    {
        return WeaponMesh->GetSocketLocation(TEXT("Trace_Tip"));
    }
    return GetActorLocation() + GetActorForwardVector() * 85.f;
}

void AIOJianWeaponActor::BeginDamageWindow(float InDamage)
{
    if (!HasAuthority()) return;

    CurrentDamage = FMath::Max(0.f, InDamage);
    bDamageWindowOpen = true;
    HitActorsThisWindow.Reset();
    PreviousBase = GetTraceBase();
    PreviousTip = GetTraceTip();

    GetWorldTimerManager().ClearTimer(DamageWindowTimer);
    GetWorldTimerManager().SetTimer(DamageWindowTimer, this, &AIOJianWeaponActor::EndDamageWindow, DamageWindowSeconds, false);
}

void AIOJianWeaponActor::EndDamageWindow()
{
    bDamageWindowOpen = false;
    HitActorsThisWindow.Reset();
}

void AIOJianWeaponActor::BeginLightAttack()
{
    BeginDamageWindow(LightDamage);
}

void AIOJianWeaponActor::BeginHeavyAttack()
{
    BeginDamageWindow(HeavyDamage);
}

void AIOJianWeaponActor::BeginLungeAttack()
{
    BeginDamageWindow(LungeDamage);
}

void AIOJianWeaponActor::BeginParry()
{
    if (!HasAuthority()) return;
    bParryWindowOpen = true;
    GetWorldTimerManager().ClearTimer(ParryTimer);
    GetWorldTimerManager().SetTimer(ParryTimer, FTimerDelegate::CreateLambda([this]()
    {
        bParryWindowOpen = false;
    }), ParryWindowSeconds, false);
}

void AIOJianWeaponActor::TraceDamage()
{
    if (!bDamageWindowOpen || !HasAuthority() || !GetWorld()) return;

    const FVector Base = GetTraceBase();
    const FVector Tip = GetTraceTip();

    TArray<FHitResult> Hits;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IOJianTrace), false, this);
    if (GetOwner()) Params.AddIgnoredActor(GetOwner());

    const FCollisionShape Shape = FCollisionShape::MakeSphere(3.5f);
    const bool bHit = GetWorld()->SweepMultiByChannel(
        Hits,
        PreviousTip,
        Tip,
        FQuat::Identity,
        ECC_Pawn,
        Shape,
        Params
    );

    if (bHit)
    {
        for (const FHitResult& Hit : Hits)
        {
            AActor* Other = Hit.GetActor();
            if (!Other || HitActorsThisWindow.Contains(Other)) continue;

            HitActorsThisWindow.Add(Other);
            UGameplayStatics::ApplyPointDamage(
                Other,
                CurrentDamage,
                (Tip - PreviousTip).GetSafeNormal(),
                Hit,
                GetInstigatorController(),
                this,
                nullptr
            );
        }
    }

    PreviousBase = Base;
    PreviousTip = Tip;
}

void AIOJianWeaponActor::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bDamageWindowOpen)
    {
        TraceDamage();
    }
}
