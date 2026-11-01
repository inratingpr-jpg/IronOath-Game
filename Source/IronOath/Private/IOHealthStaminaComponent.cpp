#include "IOHealthStaminaComponent.h"
#include "Net/UnrealNetwork.h"

UIOHealthStaminaComponent::UIOHealthStaminaComponent()
{
    SetIsReplicatedByDefault(true);
    PrimaryComponentTick.bCanEverTick = true;
}

void UIOHealthStaminaComponent::ApplyHealthDamage(float Amount)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || Amount <= 0.f) return;
    Health = FMath::Clamp(Health - Amount, 0.f, MaxHealth);
}

bool UIOHealthStaminaComponent::ConsumeStamina(float Amount)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || Amount <= 0.f || Stamina < Amount) return false;
    Stamina = FMath::Max(0.f, Stamina - Amount);
    LastStaminaUseTime = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
    return true;
}

void UIOHealthStaminaComponent::RestoreHealth(float Amount)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || Amount <= 0.f) return;
    Health = FMath::Clamp(Health + Amount, 0.f, MaxHealth);
}

void UIOHealthStaminaComponent::RestoreState(float InHealth, float InStamina)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    Health = FMath::Clamp(InHealth, 0.f, MaxHealth);
    Stamina = FMath::Clamp(InStamina, 0.f, MaxStamina);
}

void UIOHealthStaminaComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!GetOwner() || !GetOwner()->HasAuthority() || !GetWorld()) return;

    if (GetWorld()->GetTimeSeconds() - LastStaminaUseTime >= StaminaRegenDelay)
    {
        Stamina = FMath::Min(MaxStamina, Stamina + StaminaRegenPerSecond * DeltaTime);
    }
}

void UIOHealthStaminaComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIOHealthStaminaComponent, Health);
    DOREPLIFETIME(UIOHealthStaminaComponent, Stamina);
}
