---
navigation:
  parent: ae2:items-blocks-machines/items-blocks-machines-index.md
  title: Диски DISK (AE2 Things)
  icon: ae2things:disk_drive_1k
  position: 411
categories:
- tools
item_ids:
- ae2things:disk_housing
- ae2things:disk_drive_1k
- ae2things:disk_drive_4k
- ae2things:disk_drive_16k
- ae2things:disk_drive_64k
- ae2things:portable_disk_1k
- ae2things:portable_disk_4k
- ae2things:portable_disk_16k
- ae2things:portable_disk_64k
---

# Диски DISK

DISK (Deep Item Storage disK) из AE2 Things — ячейка хранения без ограничения на число типов. Обычная <ItemLink id="ae2:item_storage_cell_1k" /> держит не больше 63 разных предметов, и каждый новый тип отнимает 1/128 её объёма. У диска DISK типов сколько угодно, зато каждый предмет занимает целый байт, а не восьмую часть.

## Когда что брать

* Много разных предметов понемногу (руды, цветы, детали из разных модов) — диск DISK.
* Много одинаковых предметов (булыжник, земля, слитки) — обычная ячейка хранения: на тех же байтах в неё влезает примерно в восемь раз больше.
* Огромные запасы одного предмета — ячейки MEGA и бесконечные ячейки ExtendedAE.

## Сколько влезает

С каждых 1024 байт диска 24 байта уходят на служебные данные, остальное — по одному предмету на байт:

* <ItemLink id="ae2things:disk_drive_1k" /> — 1000 предметов;
* <ItemLink id="ae2things:disk_drive_4k" /> — 4000;
* <ItemLink id="ae2things:disk_drive_16k" /> — 16 000;
* <ItemLink id="ae2things:disk_drive_64k" /> — 64 000.

## Сборка и работа

Диск собирается на верстаке из <ItemLink id="ae2things:disk_housing" /> и компонента хранения нужного размера, как обычная ячейка из корпуса и компонента. Корпус дорогой: в нём два незеритовых слитка.

Диск вставляется в <ItemLink id="ae2:drive" /> или <ItemLink id="ae2:chest" />, как любая ячейка хранения. Переносные диски (<ItemLink id="ae2things:portable_disk_1k" /> и больше) работают как <ItemLink id="ae2:portable_item_cell_1k" />: маленький терминал прямо в руке.

## Где хранится содержимое

Содержимое диска лежит не в самом предмете, а в сохранении мира, под уникальным номером (UUID) диска. Поэтому даже тысячи типов не раздувают предмет. Если диск потерялся, оператор может вернуть его содержимое командой `/ae2things recover` с UUID; номер диска в руке показывает `/ae2things getuuid`.
