---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Фасады
  icon: facade
  icon_nbt: '{item: "minecraft:stone"}'
  position: 110
categories:
- network infrastructure
item_ids:
- ae2:facade
---

# Фасады

Фасады помогают сделать базу аккуратнее. Ими можно закрывать кабели обоих размеров, а сделать их можно из множества видов блоков.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/facades_1.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Они закрывают кабель со всех сторон, но [детали](../ae2-mechanics/cable-subparts.md) и соединения кабелей проходят сквозь них.

<GameScene zoom="6"  interactive={true}>
  <ImportStructure src="../assets/assemblies/facades_2.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Используйте их с умом, чтобы украсить базу или сделать блоки с разными текстурами на каждой стороне.

<GameScene zoom="4" interactive={true}>
  <ImportStructure src="../assets/assemblies/facades_3.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Скрытие фасадов

Фасады скрываются, если держать в любой руке <a href="network_tool.md">сетевой инструмент</a>.

С блоками за скрытыми фасадами можно взаимодействовать, не снимая фасады.

## Рецепт

Положите блок, текстура которого нужна, в центр между 4 предметами <ItemLink id="cable_anchor" />.

![Рецепт фасада](../assets/diagrams/facade_recipe.png)
