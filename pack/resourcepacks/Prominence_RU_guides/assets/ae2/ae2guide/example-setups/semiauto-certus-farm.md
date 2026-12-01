---
navigation:
  parent: example-setups/example-setups-index.md
  title: Полуавтоматическая ферма истинного кварца
  icon: certus_quartz_crystal
  position: 115
---

# Полуавтоматическая ферма истинного кварца

К сожалению, [простой ферме истинного кварца](simple-certus-farm.md) для полностью автоматической работы нужен <ItemLink id="flawless_budding_quartz" />. А для этого нужен либо [пространственный ввод-вывод](../ae2-mechanics/spatial-io.md), либо ферма прямо у [метеорита](../ae2-mechanics/meteorites.md).

Однако AE2 умеет ставить и ломать блоки, так что ферма вполне может *сама менять цветущий истинный кварц*. (Вам придётся время от времени подкладывать <ItemLink id="flawed_budding_quartz" /> во входную бочку и забирать <ItemLink id="quartz_block" /> из бочки с истощёнными блоками.)

Полностью автоматический вариант описан в разделе [«Продвинутая ферма истинного кварца»](advanced-certus-farm.md).

Эта ферма немного сложнее [простой фермы истинного кварца](simple-certus-farm.md), потому что на деле это 3 отдельные установки, втиснутые вместе.

**ЭТО СЛОЖНАЯ ПОСТРОЙКА, ГДЕ ОДНО СПРЯТАНО ЗА ДРУГИМ, — ПОВОРАЧИВАЙТЕ СЦЕНУ, ЧТОБЫ РАССМОТРЕТЬ ЕЁ СО ВСЕХ СТОРОН**

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/semiauto_certus_farm.snbt" />

  <BoxAnnotation color="#ddaaaa" min="3.7 2 1" max="4 3 2">
        (1) Плоскость уничтожения №1: настроек нет, но её можно зачаровать на «Удачу».
  </BoxAnnotation>

  <BoxAnnotation color="#ddaaaa" min="2 2 1" max="2.3 3 2">
        (2) Шина хранения №1: фильтр — кристалл истинного кварца.
        <ItemImage id="certus_quartz_crystal" scale="2" />
  </BoxAnnotation>

  <DiamondAnnotation pos="3 2.5 1.5" color="#ff0000">
    Подсеть, ломающая друзы
  </DiamondAnnotation>

  <BoxAnnotation color="#aaddaa" min="3.7 1 1" max="4 2 2">
        (3) Плоскость уничтожения №2: настроек нет, зачарована на «Шёлковое касание».
  </BoxAnnotation>

  <BoxAnnotation color="#aaddaa" min="2 1 1" max="2.3 2 2">
        (4) Шина хранения №2: фильтр — блок истинного кварца.
        <BlockImage id="quartz_block" scale="2" />
  </BoxAnnotation>

  <DiamondAnnotation pos="3 1.5 1.5" color="#00ff00">
    Подсеть, ломающая блоки истинного кварца
  </DiamondAnnotation>

  <BoxAnnotation color="#ffddaa" min="4 0.7 1" max="5 1 2">
        (5) Плоскость формирования: в настройках по умолчанию.
  </BoxAnnotation>

  <BoxAnnotation color="#ffddaa" min="2 0 1" max="2.3 1 2">
        (6) Шина импорта: в настройках по умолчанию.
  </BoxAnnotation>

  <DiamondAnnotation pos="3 0.5 1.5" color="#ddcc00">
    Подсеть, ставящая цветущие блоки
  </DiamondAnnotation>

  <BoxAnnotation color="#aaaadd" min="0.7 2 1" max="1 3 2">
        (7) Шина хранения №3: фильтр — кристалл истинного кварца. Приоритет выше, чем у основного хранилища.
        <ItemImage id="certus_quartz_crystal" scale="2" />
  </BoxAnnotation>

    <DiamondAnnotation pos="1.5 0.5 1.5" color="#00ff00">
        Вручную подкладывайте потресканные цветущие блоки истинного кварца.
        <BlockImage id="flawed_budding_quartz" scale="2" />
    </DiamondAnnotation>

    <DiamondAnnotation pos="1.5 1.5 1.5" color="#00ff00">
        Вручную забирайте блоки истинного кварца.
        <BlockImage id="quartz_block" scale="2" />
    </DiamondAnnotation>

<DiamondAnnotation pos="0.5 0.5 0" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="165" pitch="5" />
</GameScene>

## Настройки

### Ломатель друз:

* Первая <ItemLink id="annihilation_plane" /> (1) не имеет настроек, но её можно зачаровать на «Удачу».
* Первая <ItemLink id="storage_bus" /> (2) с фильтром: <ItemLink id="certus_quartz_crystal" />.

### Ломатель блоков истинного кварца:

* Вторая <ItemLink id="annihilation_plane" /> (3) не имеет настроек, но обязательно должна быть зачарована на «Шёлковое касание».
* Вторая <ItemLink id="storage_bus" /> (4) с фильтром: <ItemLink id="quartz_block" />.

### Установщик цветущих блоков:

* <ItemLink id="formation_plane" /> (5) — в настройках по умолчанию.
* <ItemLink id="import_bus" /> (6) — в настройках по умолчанию.

### В основной сети:

* Третья <ItemLink id="storage_bus" /> (7) с фильтром: <ItemLink id="certus_quartz_crystal" />; её [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority) выше, чем у основного хранилища.

## Как это работает

### Ломатель друз:

Подсеть, ломающая друзы, работает почти так же, как подсеть в [простой ферме истинного кварца](simple-certus-farm.md).

1. <ItemLink id="annihilation_plane" /> пытается сломать то, что перед ней, но может сломать только <ItemLink id="quartz_cluster" />: единственное хранилище в подсети — <ItemLink id="storage_bus" /> с фильтром «<ItemLink id="certus_quartz_crystal" />».
2. <ItemLink id="storage_bus" /> складывает кристаллы истинного кварца в бочку.

### Ломатель блоков истинного кварца

Подсеть, ломающая блоки истинного кварца, ломает истощённый цветущий блок, когда он превращается в обычный <ItemLink id="quartz_block" />. Работает она так же, как ломатель друз.

1. <ItemLink id="annihilation_plane" /> пытается сломать то, что перед ней, но может сломать только <ItemLink id="quartz_block" />: единственное хранилище в подсети — <ItemLink id="storage_bus" /> с фильтром «<ItemLink id="quartz_block" />». Плоскости нужно «Шёлковое касание», чтобы цветущий блок не портился при добыче — иначе плоскость сломает его раньше времени.
2. <ItemLink id="storage_bus" /> кладёт блок истинного кварца в бочку для истощённых блоков; вам придётся вручную бросить его в воду вместе с предметом <ItemLink id="charged_certus_quartz_crystal" />, чтобы обновить.

### Установщик цветущих блоков

Подсеть, ставящая цветущие блоки, ставит новый <ItemLink id="flawed_budding_quartz" />, когда подсеть-ломатель ломает старый истощённый.

1. <ItemLink id="import_bus" /> импортирует цветущий блок из входной бочки.
2. Единственное хранилище в подсети — <ItemLink id="formation_plane" />, которая и ставит цветущий блок.

### В основной сети

* <ItemLink id="storage_bus" /> даёт основной сети (а также [автоматизации зарядника](charger-automation.md)) доступ ко всем кристаллам истинного кварца в бочке. У неё высокий [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority), чтобы кристаллы истинного кварца возвращались в бочку, а не в основное хранилище.