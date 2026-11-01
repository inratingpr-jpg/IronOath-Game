IronOath V192 — Hit Reactions / Stagger / Knockback / Death + Ragdoll

V192 реализует runtime поверх V191.
- Light/Heavy directional hit reactions: Front/Back/Left/Right.
- GuardBreak, PoiseBreak, ParriedStagger.
- server-authoritative knockback.
- Death Montage -> Physics Asset ragdoll.
- optional partial-physics hit response (OFF по умолчанию).

Для Female B создаются 15 scaffold-анимаций и 15 Montage. Они предназначены для проверки системы и дальнейшей замены/полировки mocap/ручной анимацией.

ВАЖНО: для ragdoll Skeletal Mesh обязан иметь Physics Asset. Для воспроизведения montage в ABP нужен FullBodyReaction Slot.
NPC/животные используют тот же C++ компонент, но должны иметь свой Physics Asset и собственные Montage-профили, если скелет отличается от Female B.
