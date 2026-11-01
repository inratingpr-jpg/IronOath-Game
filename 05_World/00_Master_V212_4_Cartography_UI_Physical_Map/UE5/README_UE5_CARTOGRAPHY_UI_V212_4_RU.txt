IRONOATH V212.4 — UE5.8 CARTOGRAPHY UI / PHYSICAL MAP

1. Импортировать T_IO_Map_BaseChart_V212_4_4096x2304.png как BaseColor (sRGB ON).
2. Для быстрой проверки можно импортировать SM_IO_PhysicalMap_Open_V212_4.obj как Static Mesh.
3. Для реального открытия/складывания запустить Blender generator и экспортировать полученный skeletal map prop в UE5.
4. Создать RT_IO_MapOverlay 2048x1152 и RT_IO_MapMemory 2048x1152.
5. WBP_IO_PhysicalMap рендерит картографические vector-data в RenderTarget. UI не является отдельной географией.
6. Материал карты: BaseChart + OverlayRT + локальный MemoryRT. Emissive=0.
7. M открывает предмет карты только если он есть у персонажа. Сервер не ставится на паузу.
8. Exact player arrow/minimap/world GPS route запрещены активным V212.4 contract.
9. При открытии карты Jian combat stance должен быть завершён; карта занимает правую руку и подключает left-hand IK.
10. Character animations Equip/Unfold/Hold/Inspect/Fold/Unequip пока PENDING — не считать их готовыми .uasset.
