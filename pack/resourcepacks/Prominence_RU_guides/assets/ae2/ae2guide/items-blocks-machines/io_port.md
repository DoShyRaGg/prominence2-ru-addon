---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: МЭ-порт ввода-вывода
  icon: io_port
  position: 210
categories:
- devices
item_ids:
- ae2:io_port
---

# МЭ-порт ввода-вывода

<BlockImage id="io_port" p:powered="true" scale="8" />

Порт ввода-вывода позволяет быстро заполнять [ячейки хранения](../items-blocks-machines/storage_cells.md) из [сетевого хранилища](../ae2-mechanics/import-export-storage.md) или выгружать их туда.

Его можно поворачивать инструментом <ItemLink id="certus_quartz_wrench" />.

## Настройки

*   Порт можно настроить перемещать ячейку в выходные слоты, когда она пуста, заполнена или когда работа закончена.
*   Если вставлена <ItemLink id="redstone_card" />, появятся настройки разных условий редстоуна
*   В центре интерфейса есть стрелка, задающая направление переноса: из ячейки в [сетевое хранилище](../ae2-mechanics/import-export-storage.md) или из хранилища в ячейку.

## Улучшения

Порт ввода-вывода поддерживает следующие [улучшения](upgrade_cards.md):

*   <ItemLink id="speed_card" /> — увеличивает количество перемещаемого за операцию
*   <ItemLink id="redstone_card" /> — добавляет управление редстоуном: работа при сильном сигнале, при слабом или один раз за импульс

## Рецепт

<RecipeFor id="io_port" />
