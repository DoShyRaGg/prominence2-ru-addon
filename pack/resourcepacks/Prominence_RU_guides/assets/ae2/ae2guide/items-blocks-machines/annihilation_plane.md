---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Плоскость уничтожения
  icon: annihilation_plane
  position: 210
categories:
- devices
item_ids:
- ae2:annihilation_plane
---

# Плоскость уничтожения

<GameScene zoom="8" background="transparent">
<ImportStructure src="../assets/blocks/annihilation_plane.snbt" />
</GameScene>

Плоскость уничтожения ломает блоки и подбирает предметы. Работает она примерно как <ItemLink id="import_bus" />, отправляя всё в [сетевое хранилище](../ae2-mechanics/import-export-storage.md). Чтобы предмет был подобран, он должен коснуться грани плоскости — по площади она не собирает.

Плоскости уничтожения можно зачаровать любыми чарами кирки — так что да, можно наложить на пару плоскостей безумные уровни «Удачи» и [автоматизировать обработку руды](../example-setups/ore-fortuner.md), если сборка позволяет. Кроме того, «Шёлковое касание» работает как положено, «Эффективность» снижает расход энергии на разрушение блока, а «Прочность» даёт шанс не потратить энергию вовсе.

Это [части кабеля](../ae2-mechanics/cable-subparts.md).

**НЕ ЗАБУДЬТЕ РАЗРЕШИТЬ ФЕЙКОВЫХ ИГРОКОВ В ПРИВАТЕ ЧАНКОВ**

## Фильтрация

Плоскость уничтожения ломает блок или подбирает предмет, только если может сохранить выпавшее в своей сети. Значит, чтобы её отфильтровать, *нужно ограничить, что можно хранить в её сети* — скорее всего, поставив её в [подсеть](../ae2-mechanics/subnetworks.md). Для этого можно [разметить](cell_workbench.md) <ItemLink id="storage_bus" /> или [ячейку](../items-blocks-machines/storage_cells.md).

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/annihilation_filtering.snbt" />

  <DiamondAnnotation pos="1 0.5 0.5" color="#00ff00">
        Фильтр — то, что выпадает из ломаемого.
  </DiamondAnnotation>

  <DiamondAnnotation pos=".5 0.5 2.5" color="#00ff00">
        Разметка — то, что выпадает из ломаемого.
  </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Ещё раз: фильтр работает *по выпадающим предметам*. Например, чтобы фильтровать ломание блока <ItemLink id="minecraft:amethyst_cluster" />, нужна плоскость с «Шёлковым касанием» — иначе на всех предыдущих стадиях роста ничего не выпадает, и плоскость будет ломать их несмотря ни на что: «ничего» сеть может сохранить всегда.

## Рецепт

<RecipeFor id="annihilation_plane" />
