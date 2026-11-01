#include "IOInteractionComponent.h"
#include "IOInteractable.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"

UIOInteractionComponent::UIOInteractionComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

bool UIOInteractionComponent::TryInteract()
{
    APawn* PawnOwner = Cast<APawn>(GetOwner());
    if (!PawnOwner || !PawnOwner->GetController()) return false;

    FVector ViewLocation;
    FRotator ViewRotation;
    PawnOwner->GetController()->GetPlayerViewPoint(ViewLocation, ViewRotation);

    FHitResult Hit;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IOInteract), false, PawnOwner);
    const FVector End = ViewLocation + ViewRotation.Vector() * InteractionDistance;

    if (!GetWorld()->LineTraceSingleByChannel(Hit, ViewLocation, End, ECC_Visibility, Params)) return false;
    AActor* Target = Hit.GetActor();
    if (!Target || !Target->GetClass()->ImplementsInterface(UIOInteractable::StaticClass())) return false;

    IIOInteractable::Execute_Interact(Target, PawnOwner);
    return true;
}
