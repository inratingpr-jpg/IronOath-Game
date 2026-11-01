#include "IronOathMapPOIIconRuntimeV212_6_1.h"
FIOMapPOIRenderSpec UIronOathMapPOIIconRuntimeV212_6_1::ResolvePOIRender(EIOMapPOIKind Kind,EIOMapPOIState State,bool bResourceIdentified,FName ResourceType,bool bDangerKnown){
 FIOMapPOIRenderSpec R; if(State==EIOMapPOIState::Hidden) return R; R.bRender=true;
 switch(Kind){case EIOMapPOIKind::ResourceMine:R.BaseIcon="mine"; if(bResourceIdentified) R.BadgeIcon=FName(*FString::Printf(TEXT("ore_%s"),*ResourceType.ToString())); break;
 case EIOMapPOIKind::NaturalCave:R.BaseIcon="cave"; if(bDangerKnown) R.BadgeIcon="danger"; break;
 case EIOMapPOIKind::Campfire:R.BaseIcon="campfire";break; case EIOMapPOIKind::HomeHearth:R.BaseIcon="home";break;
 case EIOMapPOIKind::SheHearth:R.BaseIcon="she";break; case EIOMapPOIKind::CoordinateSnapshot:R.BaseIcon="coord";break;
 case EIOMapPOIKind::ManualPin:R.BaseIcon="pin";break; case EIOMapPOIKind::MountainPass:R.BaseIcon="pass";break;}
 if(State==EIOMapPOIState::DiscoveredMemory) R.InkModifier=FLinearColor(0.28f,0.25f,0.20f,0.65f);
 else if(State==EIOMapPOIState::SheShared) R.InkModifier=FLinearColor(0.62f,0.20f,0.13f,1.f);
 else if(State==EIOMapPOIState::DirectSharedCopy) R.InkModifier=FLinearColor(0.18f,0.28f,0.36f,1.f);
 return R; }
