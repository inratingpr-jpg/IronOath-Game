V200 UE5.8 порядок:
1) Скопировать PluginSource в Plugins/IronOathAnimationRuntime и пересобрать проект.
2) Использовать тот же IronOathLedgeComponent — V200 заменяет его runtime-реализацию.
3) 00_PRECHECK_LEDGE_TRANSFER_V200_UE58.py
4) 01_BUILD_LEDGE_TRANSFER_ANIMS_V200_UE58.py
5) 02_CREATE_LEDGE_TRANSFER_MONTAGES_V200_UE58.py
6) AnimBP: добавить Slot FullBodyLedgeTransfer в Ledge branch. V199 Hang/Shimmy BlendSpace остаётся.
7) Input: TryCornerTurn(-1/+1); TryLedgeTransfer(Side -1..1, Vertical -1..1).
8) Production root-motion: Motion Warping targets LedgeCornerEnd и LedgeTransferEnd.
9) 03_VALIDATE_LEDGE_TRANSFER_V200_UE58.py и PIE/multiplayer test.
