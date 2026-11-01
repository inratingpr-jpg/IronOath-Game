#include "IronOathLadderComponent.h"
#include "Math/RotationMatrix.h"

UIronOathLadderComponent::UIronOathLadderComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

FVector UIronOathLadderComponent::GetBottomWorld() const { return GetComponentLocation(); }
FVector UIronOathLadderComponent::GetTopWorld() const { return GetComponentLocation() + GetUpVector() * FMath::Max(0.f, LadderHeight); }
FVector UIronOathLadderComponent::GetLadderForward() const { return GetForwardVector().GetSafeNormal(); }
FVector UIronOathLadderComponent::GetLadderRight() const { return GetRightVector().GetSafeNormal(); }
FVector UIronOathLadderComponent::GetLadderUp() const { return GetUpVector().GetSafeNormal(); }
FRotator UIronOathLadderComponent::GetCharacterFacingRotation() const { return FRotationMatrix::MakeFromX(-GetLadderForward()).Rotator(); }
FVector UIronOathLadderComponent::GetClimbLinePoint(float HeightCm) const
{
    return GetBottomWorld() + GetLadderUp() * FMath::Clamp(HeightCm, 0.f, FMath::Max(0.f, LadderHeight)) + GetLadderForward() * CharacterStandOff;
}
int32 UIronOathLadderComponent::GetRungCount() const { return FMath::Max(2, FMath::FloorToInt(FMath::Max(0.f,LadderHeight) / FMath::Max(1.f,RungSpacing)) + 1); }
FVector UIronOathLadderComponent::GetRungWorldLocation(int32 RungIndex, float LateralOffset, float ForwardOffset) const
{
    const int32 MaxIndex = GetRungCount() - 1;
    const float H = FMath::Clamp(RungIndex, 0, MaxIndex) * FMath::Max(1.f, RungSpacing);
    return GetBottomWorld() + GetLadderUp() * FMath::Min(H, LadderHeight) + GetLadderRight() * LateralOffset + GetLadderForward() * ForwardOffset;
}
static FVector IOTransformLocal(const UIronOathLadderComponent* C, const FVector& V)
{
    return C->GetComponentTransform().TransformPosition(V);
}
FVector UIronOathLadderComponent::GetBottomEntryWorld() const { return IOTransformLocal(this, BottomEntryOffsetLocal); }
FVector UIronOathLadderComponent::GetBottomExitWorld() const { return IOTransformLocal(this, BottomExitOffsetLocal); }
FVector UIronOathLadderComponent::GetTopEntryWorld() const { return GetTopWorld() + GetComponentTransform().TransformVectorNoScale(TopEntryOffsetLocal); }
FVector UIronOathLadderComponent::GetTopExitWorld() const { return GetTopWorld() + GetComponentTransform().TransformVectorNoScale(TopExitOffsetLocal); }
