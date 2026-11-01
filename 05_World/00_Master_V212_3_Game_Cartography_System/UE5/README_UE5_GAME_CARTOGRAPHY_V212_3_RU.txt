UE5.8 INTEGRATION V212.3
1. Импортировать/читать vector geography из V212.2 как авторитетные слои.
2. Создать UMapKnowledgeComponent на PlayerState (server authoritative).
3. На серверном movement sampling обновлять 125m cell -> TRAVERSED.
4. POI discovery проверять сервером по радиусу и типу.
5. UMG Map Widget рендерит vector layers через WorldToUV; не использует отдельную нарисованную географию.
6. Не добавлять точный player arrow по умолчанию.
7. M должен проверить наличие map item; в multiplayer игра не ставится на pause.
8. Map unfold/fold animation остаётся pending до отдельного character animation pass.
