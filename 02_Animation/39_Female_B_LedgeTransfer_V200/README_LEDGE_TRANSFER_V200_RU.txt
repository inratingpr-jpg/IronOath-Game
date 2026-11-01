IronOath V200 — Ledge Corner Turn + Ledge-to-Ledge Transfer

V200 расширяет V199 без изменения скелета.
Corner Turn: внутренние/внешние углы, слева/справа, с повторной wall/top/capsule проверкой.
Transfer: прыжок к соседнему/верхнему/нижнему краю с серверной проверкой диапазона и свободной дуги capsule.
Если transfer прерывается физическим препятствием или целевая точка перестала быть свободной — персонаж уходит в MOVE_Falling, а не телепортируется.
Production root-motion может использовать FullBodyLedgeTransfer + Motion Warping targets LedgeCornerEnd/LedgeTransferEnd.
