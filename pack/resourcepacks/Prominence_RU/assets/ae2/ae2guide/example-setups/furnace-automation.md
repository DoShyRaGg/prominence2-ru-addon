---
navigation:
  parent: example-setups/example-setups-index.md
  title: Автоматизация печи
  icon: minecraft:furnace
---

# Автоматизация печи

Учтите: здесь используется <ItemLink id="pattern_provider" />, так что схема рассчитана на встраивание в вашу систему [автокрафта](../ae2-mechanics/autocrafting.md). Если нужно просто автоматизировать отдельную печь, используйте воронки, сундуки и тому подобное.

Автоматизировать <ItemLink id="minecraft:furnace" /> немного сложнее, чем простые машины вроде [зарядника](../example-setups/charger-automation.md). Печи нужен ввод с двух разных сторон и вывод с третьей: переплавляемый предмет подаётся сверху, топливо — сбоку, а результат забирается снизу.

Можно поставить сверху <ItemLink id="pattern_provider" />, сбоку — <ItemLink id="export_bus" />, постоянно подающий топливо, а снизу — <ItemLink id="import_bus" />, забирающую результат в сеть. Но это 3 [канала](../ae2-mechanics/channels.md).

Вот как обойтись всего 1 каналом:

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/furnace_automation.snbt" />

<BoxAnnotation color="#dddddd" min="1 0 0" max="2 1 1">
        (1) Поставщик шаблонов: направленный вариант (сделан гаечным ключом из истинного кварца), с нужными шаблонами обработки.

        ![Шаблон для железа](../assets/diagrams/furnace_pattern_small.png)
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 1 0" max="2 1.3 1">
        (2) Интерфейс: в настройках по умолчанию.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 1 0" max="1.3 2 1">
        (3) Шина хранения №1: фильтр — уголь.
        <ItemImage id="minecraft:coal" scale="2" />
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="0 2 0" max="1 2.3 1">
        (4) Шина хранения №2: фильтр с картой-инвертером — всё, кроме угля.
        <Row><ItemImage id="minecraft:coal" scale="2" /><ItemImage id="inverter_card" scale="2" /></Row>
  </BoxAnnotation>

<DiamondAnnotation pos="4 0.5 0.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

* <ItemLink id="pattern_provider" /> (1) — в настройках по умолчанию, с нужными шаблонами (<ItemLink id="processing_pattern" />). Чтобы сделать его направленным, примените к нему <ItemLink id="certus_quartz_wrench" />.

  ![Шаблон для железа](../assets/diagrams/furnace_pattern.png)

* <ItemLink id="interface" /> (2) — в настройках по умолчанию.
* Первая <ItemLink id="storage_bus" /> (3) — с фильтром на уголь или любое другое топливо, которым вы пользуетесь.
* Вторая <ItemLink id="storage_bus" /> (4) — с фильтром, исключающим ваше топливо (для этого нужна <ItemLink id="inverter_card" />).

## Как это работает

1. <ItemLink id="pattern_provider" /> заталкивает ингредиенты в устройство <ItemLink id="interface" />. (На самом деле, ради оптимизации, он выталкивает их прямо через шины хранения, как будто это продолжение его граней. В интерфейс предметы так и не попадают.)
2. Интерфейс настроен ничего не хранить, поэтому пытается отправить ингредиенты в [сетевое хранилище](../ae2-mechanics/import-export-storage.md).
3. Единственное хранилище в зелёной подсети — шины хранения (<ItemLink id="storage_bus" />). Шина с фильтром на уголь кладёт уголь в слот топлива печи через боковую грань. Шина с фильтром «НЕ уголь» кладёт переплавляемое в верхний слот через верхнюю грань.
4. Печь делает своё печное дело
5. Воронка забирает результат снизу печи и кладёт его в слоты возврата поставщика, возвращая в основную сеть.
