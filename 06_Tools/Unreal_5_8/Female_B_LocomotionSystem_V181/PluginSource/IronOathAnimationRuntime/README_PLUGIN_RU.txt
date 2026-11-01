IronOathAnimationRuntime — optional UE5.8 runtime plugin

1. Copy folder IronOathAnimationRuntime into <Project>/Plugins/.
2. Open .uproject; allow Unreal/Visual Studio to build the plugin.
3. Enable plugin if the Editor asks, then restart.
4. Re-run 02_CREATE_ANIMBLUEPRINT_SHELL_V181_UE58.py or reparent ABP_FemaleB to IronOathFemaleBAnimInstance.

The plugin only calculates locomotion variables. It does not move the actor and does not use root motion. CharacterMovement stays authoritative.
