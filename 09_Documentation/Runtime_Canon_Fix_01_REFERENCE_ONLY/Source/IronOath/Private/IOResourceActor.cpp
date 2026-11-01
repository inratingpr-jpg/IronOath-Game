#include "IOResourceActor.h"
#include "IOTerrainActor.h"
#include "IOPlayerCharacter.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/UObjectGlobals.h"

AIORResourceActor::AIORResourceActor()
{
    PrimaryActorTick.bCanEverTick = false;
    SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("SceneRoot"));
    RootComponent = SceneRoot;
    MainMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("MainMesh"));
    MainMesh->SetupAttachment(SceneRoot);
    MainMesh->SetCollisionProfileName(TEXT("BlockAll"));
    FoliageMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FoliageMesh"));
    FoliageMesh->SetupAttachment(SceneRoot);
    FoliageMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    OreVeins = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("OreVeins"));
    OreVeins->SetupAttachment(SceneRoot);
    OreVeins->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void AIORResourceActor::Configure(FName InResourceType)
{
    ResourceType = InResourceType;
    UStaticMesh* CylinderMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    UStaticMesh* SphereMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    UStaticMesh* CubeMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
    UMaterialInterface* BasicMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

    MainMesh->SetRelativeLocation(FVector::ZeroVector);
    MainMesh->SetRelativeScale3D(FVector(1.0f));
    FoliageMesh->SetVisibility(false, true);
    OreVeins->ClearInstances();
    OreVeins->SetVisibility(false, true);

    if (ResourceType == TEXT("Wood"))
    {
        if (CylinderMesh) MainMesh->SetStaticMesh(CylinderMesh);
        MainMesh->SetRelativeLocation(FVector(0.0f, 0.0f, 250.0f));
        MainMesh->SetRelativeScale3D(FVector(0.55f, 0.55f, 5.0f));
        if (SphereMesh) FoliageMesh->SetStaticMesh(SphereMesh);
        FoliageMesh->SetRelativeLocation(FVector(0.0f, 0.0f, 560.0f));
        FoliageMesh->SetRelativeScale3D(FVector(4.5f, 4.2f, 4.8f));
        FoliageMesh->SetVisibility(true, true);
        HitsRemaining = 4;
        if (BasicMaterial)
        {
            UMaterialInstanceDynamic* Tint = MainMesh->CreateAndSetMaterialInstanceDynamicFromMaterial(0, BasicMaterial);
            if (Tint) Tint->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.28f, 0.18f, 0.08f));
            UMaterialInstanceDynamic* LeafTint = FoliageMesh->CreateAndSetMaterialInstanceDynamicFromMaterial(0, BasicMaterial);
            if (LeafTint) LeafTint->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.16f, 0.34f, 0.14f));
        }
        ApplySeason(0);
    }
    else if (ResourceType == TEXT("Stone"))
    {
        if (SphereMesh) MainMesh->SetStaticMesh(SphereMesh);
        MainMesh->SetRelativeLocation(FVector(0.0f, 0.0f, 65.0f));
        MainMesh->SetRelativeScale3D(FVector(1.35f, 1.05f, 0.78f));
        HitsRemaining = 4;
    }
    else if (ResourceType == TEXT("Copper") || ResourceType == TEXT("Iron") ||
        ResourceType == TEXT("Gold") || ResourceType == TEXT("Silver") ||
        ResourceType == TEXT("Tin"))
    {
        if (SphereMesh) MainMesh->SetStaticMesh(SphereMesh);
        MainMesh->SetRelativeLocation(FVector(0.0f, 0.0f, 63.0f));
        MainMesh->SetRelativeScale3D(FVector(1.45f, 1.22f, 0.92f));
        HitsRemaining = 8;

        FLinearColor OreColor(0.72f, 0.30f, 0.12f);
        if (ResourceType == TEXT("Iron")) OreColor = FLinearColor(0.35f, 0.38f, 0.40f);
        else if (ResourceType == TEXT("Gold")) OreColor = FLinearColor(0.95f, 0.69f, 0.12f);
        else if (ResourceType == TEXT("Silver")) OreColor = FLinearColor(0.78f, 0.83f, 0.87f);
        else if (ResourceType == TEXT("Tin")) OreColor = FLinearColor(0.66f, 0.34f, 0.17f);

        if (BasicMaterial)
        {
            UMaterialInstanceDynamic* RockTint = MainMesh->CreateAndSetMaterialInstanceDynamicFromMaterial(0, BasicMaterial);
            if (RockTint) RockTint->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.19f, 0.20f, 0.20f));
        }
        if (CubeMesh)
        {
            OreVeins->SetStaticMesh(CubeMesh);
            OreVeins->SetVisibility(true, true);
            const FVector VeinLocations[] = {
                FVector(30.0f, -30.0f, 98.0f), FVector(-45.0f, -25.0f, 94.0f),
                FVector(24.0f, 35.0f, 97.0f), FVector(-30.0f, 43.0f, 90.0f),
                FVector(0.0f, -52.0f, 88.0f), FVector(55.0f, 0.0f, 93.0f),
                FVector(-56.0f, 0.0f, 92.0f), FVector(0.0f, 15.0f, 106.0f)
            };
            for (int32 Index = 0; Index < UE_ARRAY_COUNT(VeinLocations); ++Index)
            {
                const float Scale = (Index % 3 == 0) ? 0.30f : 0.22f;
                const FRotator Rotation(15.0f * (Index % 4), 27.0f * Index, 19.0f * (Index % 5));
                OreVeins->AddInstance(FTransform(Rotation, VeinLocations[Index], FVector(Scale, Scale * 0.75f, Scale * 0.42f)));
            }
            if (BasicMaterial)
            {
                UMaterialInstanceDynamic* VeinTint = OreVeins->CreateAndSetMaterialInstanceDynamic(0);
                if (VeinTint) VeinTint->SetVectorParameterValue(TEXT("Color"), OreColor);
            }
        }
    }
    else
    {
        if (SphereMesh) MainMesh->SetStaticMesh(SphereMesh);
        MainMesh->SetRelativeLocation(FVector(0.0f, 0.0f, 40.0f));
        MainMesh->SetRelativeScale3D(FVector(0.78f, 0.78f, 0.55f));
        HitsRemaining = 2;
    }
}

void AIORResourceActor::ApplySeason(int32 SeasonIndex)
{
    if (ResourceType != TEXT("Wood") || !FoliageMesh) return;
    UMaterialInstanceDynamic* LeafTint = Cast<UMaterialInstanceDynamic>(FoliageMesh->GetMaterial(0));
    if (!LeafTint) return;

    const bool bTropical = AIOTerrainActor::GetBiomeAt(GetActorLocation().X, GetActorLocation().Y) == EIOBiome::Jungle;
    const FLinearColor SeasonalColors[] = {
        FLinearColor(0.16f, 0.36f, 0.15f), FLinearColor(0.13f, 0.40f, 0.14f),
        FLinearColor(0.43f, 0.25f, 0.09f), FLinearColor(0.72f, 0.79f, 0.82f)
    };
    LeafTint->SetVectorParameterValue(TEXT("Color"), bTropical ? FLinearColor(0.09f, 0.36f, 0.12f) :
        SeasonalColors[FMath::Clamp(SeasonIndex, 0, UE_ARRAY_COUNT(SeasonalColors) - 1)]);
}

void AIORResourceActor::Harvest(AIOPlayerCharacter* Player)
{
    if (!Player) return;
    if (ResourceType == TEXT("Wood"))
    {
        if (!Player->TryAddItem(TEXT("Wood"), Player->HasHatchet() ? 3 : 1)) return;
    }
    else if (ResourceType == TEXT("Stone"))
    {
        if (!Player->TryAddItem(TEXT("Stone"), 1)) return;
    }
    else if (ResourceType == TEXT("Copper") || ResourceType == TEXT("Iron") ||
        ResourceType == TEXT("Gold") || ResourceType == TEXT("Silver") ||
        ResourceType == TEXT("Tin"))
    {
        if (!Player->TryAddItem(ResourceType, 1)) return;
    }
    else
    {
        if (!Player->TryAddItem(TEXT("Fiber"), 1)) return;
        if (FMath::FRand() < 0.55f) Player->TryAddItem(TEXT("Berries"), 1);
    }

    --HitsRemaining;
    if (HitsRemaining <= 0) Destroy();
}
