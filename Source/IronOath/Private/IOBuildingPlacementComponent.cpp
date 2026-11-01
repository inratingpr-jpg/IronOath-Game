#include "IOBuildingPlacementComponent.h"
#include "Engine/World.h"

UIOBuildingPlacementComponent::UIOBuildingPlacementComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

FIOPlacementResult UIOBuildingPlacementComponent::ValidateFoundationPlacement(
    const FVector& DesiredLocation,
    const FRotator& DesiredRotation,
    const FVector& HalfExtents) const
{
    FIOPlacementResult Result;
    if (!GetWorld())
    {
        Result.Reason = TEXT("No world.");
        return Result;
    }

    FHitResult GroundHit;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IOFoundationGround), false, GetOwner());
    const FVector Start = DesiredLocation + FVector(0, 0, GroundTraceHalfHeight);
    const FVector End = DesiredLocation - FVector(0, 0, GroundTraceHalfHeight);

    if (!GetWorld()->LineTraceSingleByChannel(GroundHit, Start, End, ECC_Visibility, Params))
    {
        Result.Reason = TEXT("No supporting terrain.");
        return Result;
    }

    Result.GroundLocation = GroundHit.ImpactPoint;
    Result.GroundNormal = GroundHit.ImpactNormal;
    Result.SlopeDegrees = FMath::RadiansToDegrees(FMath::Acos(FVector::DotProduct(Result.GroundNormal.GetSafeNormal(), FVector::UpVector)));

    if (Result.SlopeDegrees > MaxFoundationSlopeDegrees)
    {
        Result.Reason = TEXT("Terrain is too steep.");
        return Result;
    }

    TArray<FOverlapResult> Overlaps;
    const FCollisionShape Shape = FCollisionShape::MakeBox(HalfExtents);
    const bool bBlocked = GetWorld()->OverlapMultiByChannel(
        Overlaps,
        Result.GroundLocation + FVector(0, 0, HalfExtents.Z),
        DesiredRotation.Quaternion(),
        ECC_WorldStatic,
        Shape,
        Params
    );

    if (bBlocked)
    {
        for (const FOverlapResult& Overlap : Overlaps)
        {
            if (Overlap.GetActor() && Overlap.GetActor() != GetOwner())
            {
                Result.Reason = TEXT("Placement overlaps existing world geometry.");
                return Result;
            }
        }
    }

    Result.bValid = true;
    Result.Reason = TEXT("Valid foundation placement.");
    return Result;
}
