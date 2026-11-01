IronOath Female B v212.1P — FULL CHARACTER PRODUCTION READY

АКТИВНЫЙ FBX:
IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx

Статус: PASS / PRODUCTION READY

Что подтверждено финальным QA:
- 38 012 вершин
- 87 morph Shape geometries, все имена уникальны
- 61 LimbNode, все имена уникальны
- 61 Cluster deformers
- 1 mesh geometry / 1 material / 4 texture nodes / 4 video nodes
- topology / UV / vertex order / geometry arrays / morph arrays / skin arrays не менялись на финальном этапе
- посадка белья v212.1L сохранена
- skin/body material polish v212.1M сохранён
- body shape v212.1N сохранён
- limb/hand/foot cleanup v212.1O сохранён

ИСПРАВЛЕНО НА v212.1P:
- удалены 4 оставшиеся абсолютные ссылки /mnt/pfs/server/... из скрытых Video Properties70 полей FBX
- все 4 основные текстуры теперь имеют относительные пути к соседней .fbm папке
- roughness и metallic направлены на версии v212.1M

Для Blender:
File -> Import -> FBX и выбрать активный FBX. .fbm папку не перемещать отдельно от FBX.

Для UE5:
Импортировать активный FBX как Skeletal Mesh и включить Import Morph Targets. До замены рабочей Female B сначала импортировать как отдельный тестовый asset.
