---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Плоскость формирования
  icon: formation_plane
  position: 210
categories:
- devices
item_ids:
- ae2:formation_plane
---

# Плоскость формирования

<GameScene zoom="8" background="transparent">
  <ImportStructure src="../assets/blocks/formation_plane.snbt" />
</GameScene>

Плоскость формирования ставит блоки и выбрасывает предметы. Она работает примерно как <ItemLink id="storage_bus" /> в режиме «только вставка»: ставит или выбрасывает то, что в неё «складывают» [устройства](../ae2-mechanics/devices.md), отправляющие предметы в [сетевое хранилище](../ae2-mechanics/import-export-storage.md), — например, <ItemLink id="import_bus" /> и <ItemLink id="interface" />.

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/formation_plane_demonstration.snbt" />
  <IsometricCamera yaw="255" pitch="30" />
</GameScene>

Это [устройство](../ae2-mechanics/devices.md) использует ту же механику, что и шины хранения в схемах вроде [подсетей-«труб»](../example-setups/pipe-subnet.md), и может заменить в них шины хранения, если предметы нужно выбрасывать или ставить блоками, а не переносить.

Это [части кабеля](../ae2-mechanics/cable-subparts.md).

**НЕ ЗАБУДЬТЕ РАЗРЕШИТЬ ФЕЙКОВЫХ ИГРОКОВ В ПРИВАТЕ ЧАНКОВ**

## Фильтрация

По умолчанию плоскость ставит или выбрасывает что угодно. Предметы в слотах фильтра работают как белый список: ставиться будут только они.

Предметы и жидкости можно перетаскивать в слоты из JEI/REI, даже если у вас их нет.

Нажмите ПКМ ёмкостью с жидкостью (ведром или баком), чтобы поставить в фильтр саму жидкость, а не ведро или бак.

## Приоритет

Приоритет задаётся нажатием на гаечный ключ в правом верхнем углу интерфейса. Предметы, поступающие в сеть, в первую очередь идут в хранилище с наивысшим приоритетом.

## Настройки

*   Плоскость можно настроить ставить блоки в мире или выбрасывать предметы

## Улучшения

Плоскость формирования поддерживает следующие [улучшения](upgrade_cards.md):

*   <ItemLink id="capacity_card" /> — добавляет слоты фильтра
*   <ItemLink id="fuzzy_card" /> — позволяет фильтровать по степени износа и/или игнорировать NBT предметов
*   <ItemLink id="inverter_card" /> — превращает белый список фильтра в чёрный

## Рецепт

<RecipeFor id="formation_plane" />
