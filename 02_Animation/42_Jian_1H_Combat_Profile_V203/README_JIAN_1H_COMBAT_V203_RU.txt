IRONOATH — PART 3 / JIAN 1H COMBAT PROFILE V203

Цель:
Заменить заблокированный generic oneHand combat из V202 на именованный профиль китайского Jian.

Что готово в этом проходе:
- отдельный runtime-профиль jian1H;
- 3 лёгких удара: два компактных диагональных реза + прямой укол;
- тяжёлый шаг-рез;
- прямой колющий выпад с ограниченным Root Motion/Motion Warp;
- parry/deflect вместо постоянного shield-style block;
- counter thrust после успешного parry;
- 4-way combat movement, stance, turn, recovery, recoil;
- notify/combo/weapon-trace таблицы;
- привязка к SM_IO_Chinese_Jian_01 и Grip V2.

Что НЕ готово физически:
В архиве PART 3 нет реальных FBX/UAsset боевых клипов. Поэтому новые движения честно имеют статус ANIMATION_ASSET_PENDING.
Я не создавал фиктивные .uasset.

Ножны:
Equip/Unequip остаются PENDING_SCABBARD_ASSET. Бой с уже вынутым мечом поддерживается.

Следующий production-шаг:
1) получить/создать реальные Jian animation clips;
2) ретаргет на Female B;
3) поставить notify windows из V203;
4) проверить Grip V2, guard clearance и self-intersection;
5) PIE/network QA UE5.8.
