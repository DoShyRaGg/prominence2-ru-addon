---
navigation:
  parent: example-setups/example-setups-index.md
  title: Продвинутая ферма истинного кварца
  icon: certus_quartz_crystal
  position: 120
---

# Продвинутая ферма истинного кварца

По сути это та же [полуавтоматическая ферма истинного кварца](semiauto-certus-farm.md), только полностью встроенная в МЭ-систему.

Вместо большого запаса цветущих блоков, которые время от времени приходится обновлять вручную, эта установка делает это сама с помощью [автоматизации зарядника](charger-automation.md) и [автоматизации бросания в воду](throw-in-water-automation.md).

**ЭТО СЛОЖНАЯ ПОСТРОЙКА, ГДЕ ОДНО СПРЯТАНО ЗА ДРУГИМ, — ПОВОРАЧИВАЙТЕ СЦЕНУ, ЧТОБЫ РАССМОТРЕТЬ ЕЁ СО ВСЕХ СТОРОН**

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/advanced_certus_farm.snbt" />

  <BoxAnnotation color="#ddaaaa" min="3.7 2 1" max="4 3 2">
        (1) Плоскость уничтожения №1: настроек нет, но её можно зачаровать на «Удачу».
  </BoxAnnotation>

  <BoxAnnotation color="#ddaaaa" min="2 2 1.7" max="3 3 2">
        (2) Шина хранения №1: фильтр — кристалл истинного кварца.
        <ItemImage id="certus_quartz_crystal" scale="2" />
  </BoxAnnotation>

  <DiamondAnnotation pos="3 2.5 1.5" color="#ff0000">
    Подсеть, ломающая друзы
  </DiamondAnnotation>

  <BoxAnnotation color="#aaddaa" min="3.7 1 1" max="4 2 2">
        (3) Плоскость уничтожения №2: настроек нет, зачарована на «Шёлковое касание».
  </BoxAnnotation>

  <BoxAnnotation color="#aaddaa" min="2 1 1.7" max="3 2 2">
        (4) Шина хранения №2: фильтр — блок истинного кварца.
        <BlockImage id="quartz_block" scale="2" />
  </BoxAnnotation>

  <DiamondAnnotation pos="3 1.5 1.5" color="#00ff00">
    Подсеть, ломающая блоки истинного кварца
  </DiamondAnnotation>

  <BoxAnnotation color="#ffddaa" min="4 0.7 1" max="5 1 2">
        (5) Плоскость формирования: в настройках по умолчанию.
  </BoxAnnotation>

  <BoxAnnotation color="#ffddaa" min="2 0.7 2" max="3 1 3">
        (6) Шина импорта: фильтр — потресканный цветущий блок истинного кварца.
        <BlockImage id="flawed_budding_quartz" scale="2" />
  </BoxAnnotation>

  <DiamondAnnotation pos="3 0.5 1.5" color="#ddcc00">
    Подсеть, ставящая цветущие блоки
  </DiamondAnnotation>

  <BoxAnnotation color="#aaaadd" min="1.7 2 2" max="2 3 3">
        (7) Шина хранения №3: фильтр — кристалл истинного кварца. Приоритет выше, чем у основного хранилища.
        <ItemImage id="certus_quartz_crystal" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#aaaadd" min="2 1 2" max="3 2 3">
        (8) Интерфейс: держит в себе 1 потресканный цветущий блок истинного кварца, в нём карта изготовления.
        <Row><BlockImage id="flawed_budding_quartz" scale="2" /> <ItemImage id="crafting_card" scale="2" /></Row>
  </BoxAnnotation>

<DiamondAnnotation pos="1.5 0.5 0" color="#00ff00">
        К основной сети, автоматизации зарядника и автоматизации бросания в воду
        <Row>
        <GameScene zoom="3" background="transparent">
          <ImportStructure src="../assets/assemblies/charger_automation.snbt" />
          <IsometricCamera yaw="195" pitch="30" />
        </GameScene>
        <GameScene zoom="3" background="transparent">
          <ImportStructure src="../assets/assemblies/throw_in_water.snbt" />
          <IsometricCamera yaw="195" pitch="30" />
        </GameScene>
        </Row>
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
* <ItemLink id="import_bus" /> (6) с фильтром: <ItemLink id="flawed_budding_quartz" />.

### В основной сети:

* Третья <ItemLink id="storage_bus" /> (7) с фильтром: <ItemLink id="certus_quartz_crystal" />; её [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority) выше, чем у основного хранилища.
* <ItemLink id="interface" /> (8) держит в себе 1 потресканный цветущий блок истинного кварца; в нём установлена <ItemLink id="crafting_card" />.

## Как это работает

### Ломатель друз:

Подсеть, ломающая друзы, работает почти так же, как подсеть в [простой ферме истинного кварца](simple-certus-farm.md).

1. <ItemLink id="annihilation_plane" /> пытается сломать то, что перед ней, но может сломать только <ItemLink id="quartz_cluster" />: единственное хранилище в подсети — <ItemLink id="storage_bus" /> с фильтром «<ItemLink id="certus_quartz_crystal" />».
2. <ItemLink id="storage_bus" /> складывает кристаллы истинного кварца в бочку.

### Ломатель блоков истинного кварца

Подсеть, ломающая блоки истинного кварца, ломает истощённый цветущий блок, когда он превращается в обычный <ItemLink id="quartz_block" />. Работает она так же, как ломатель друз.

1. <ItemLink id="annihilation_plane" /> пытается сломать то, что перед ней, но может сломать только <ItemLink id="quartz_block" />: единственное хранилище в подсети — <ItemLink id="storage_bus" /> с фильтром «<ItemLink id="quartz_block" />». Плоскости нужно «Шёлковое касание», чтобы цветущий блок не портился при добыче — иначе плоскость сломает его раньше времени.
2. <ItemLink id="storage_bus" /> кладёт блок истинного кварца в <ItemLink id="interface" />, и [автоматизация бросания в воду](throw-in-water-automation.md) делает из него новый <ItemLink id="flawed_budding_quartz" />.

### Установщик цветущих блоков

Подсеть, ставящая цветущие блоки, ставит новый <ItemLink id="flawed_budding_quartz" />, когда подсеть-ломатель ломает старый истощённый.

1. <ItemLink id="import_bus" /> импортирует цветущий блок из устройства <ItemLink id="interface" /> в [сетевое хранилище](../ae2-mechanics/import-export-storage.md)
2. Единственное хранилище в подсети — <ItemLink id="formation_plane" />, которая и ставит цветущий блок.

### В основной сети

* <ItemLink id="storage_bus" /> даёт основной сети (а также [автоматизации зарядника](charger-automation.md)) доступ ко всем кристаллам истинного кварца в бочке. У неё высокий [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority), чтобы кристаллы истинного кварца возвращались в бочку, а не в основное хранилище.
* <ItemLink id="interface" /> даёт подсети, ставящей цветущие блоки, доступ к предмету <ItemLink id="flawed_budding_quartz" />, а подсети, ломающей блоки истинного кварца, — способ вернуть истощённые блоки в основную сеть. Благодаря предмету <ItemLink id="crafting_card" /> интерфейс может заказывать новые цветущие блоки через [автокрафт](../ae2-mechanics/autocrafting.md) основной сети.