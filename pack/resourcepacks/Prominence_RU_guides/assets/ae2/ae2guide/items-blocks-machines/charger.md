---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Зарядник
  icon: charger
  position: 310
categories:
- machines
item_ids:
- ae2:charger
---

# Зарядник

<BlockImage id="charger" scale="8" />

Зарядник позволяет заряжать поддерживаемые инструменты, а также <ItemLink id="certus_quartz_crystal" />.

Энергию можно подавать сверху или снизу — [кабелями](cables.md) AE2 или энергокабелями других модов. Он принимает и энергию AE2 (AE), и Forge Energy (FE). Предметы можно вставлять и забирать с любой стороны. Забрать можно только результат, так что фильтры, чтобы не вытянуть кристаллы истинного кварца вместо заряженных, не нужны. Для удобства автоматизации его можно поворачивать инструментом <ItemLink id="certus_quartz_wrench" />.

В нём из предмета <ItemLink id="certus_quartz_crystal" /> получается <ItemLink id="charged_certus_quartz_crystal" />, а из предмета <ItemLink id="minecraft:compass" /> — <ItemLink id="meteorite_compass" />.

Чтобы запитать его вручную, поставьте сверху или снизу <ItemLink id="crank" /> и нажимайте по нему ПКМ, пока предмет не зарядится.

Также служит рабочим местом для жителя AE2.

## Простая автоматизация

Например, благодаря возможности поворота зарядники можно полуавтоматизировать так:

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/charger_hopper.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Рецепт

<RecipeFor id="charger" />
