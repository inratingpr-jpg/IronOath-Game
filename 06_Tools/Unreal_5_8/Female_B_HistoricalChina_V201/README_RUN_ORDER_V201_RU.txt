V201 RUN ORDER
1. Заменить Plugin на Female_B_HistoricalChina_V201/PluginSource.
2. Compile UE5.8.
3. Запустить 00_PRECHECK_HISTORICAL_V201_UE58.py.
4. Убедиться, что UIronOathAgilityComponent.bHistoricalChinaV201=true.
5. Убедиться, что UIronOathTraversalComponent.bHistoricalChinaV201=true.
6. Убедиться, что UIronOathLedgeComponent.bHistoricalRiskModelV201=true.
7. PIE: проверить grab при разных скоростях/стамине, transfer fail->fall, stamina exhaustion->drop, lethal cliff.
8. Запустить 01_VALIDATE_HISTORICAL_V201_UE58.py.
