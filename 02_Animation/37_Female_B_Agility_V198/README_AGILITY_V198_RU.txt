IRONOATH V198 — SPRINT VAULT / SLIDE / DIVE ROLL

SprintVault расширяет V197 traversal и не обходит проверки препятствия.
Slide и DiveRoll реализованы отдельным UIronOathAgilityComponent.
Оба действия временно переводят персонажа в низкий профиль через штатный Crouch, используют серверный контроль скорости и восстанавливают параметры CharacterMovement после завершения.
Никакой неуязвимости в DiveRoll не добавлено.
Технические анимации нужны для механической проверки; production root-motion можно заменить позже.
