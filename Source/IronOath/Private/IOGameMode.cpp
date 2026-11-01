#include "IOGameMode.h"
#include "IOCharacter.h"

AIOGameMode::AIOGameMode()
{
    DefaultPawnClass = AIOCharacter::StaticClass();
}
