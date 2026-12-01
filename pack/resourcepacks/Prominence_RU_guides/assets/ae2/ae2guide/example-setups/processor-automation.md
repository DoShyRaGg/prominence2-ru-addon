---
navigation:
  parent: example-setups/example-setups-index.md
  title: Автоматизация процессоров
  icon: inscriber
---

# Автоматизация производства процессоров

Автоматизировать [процессоры](../items-blocks-machines/processors.md) можно многими способами; вот один из них.

Эту общую схему можно собрать на любых логистических трубах, каналах, проводах — как бы они ни назывались в моде, — лишь бы их можно было фильтровать.

![Схема процесса](../assets/diagrams/processor_flow_diagram.png)

Здесь подробно описано, как обойтись только AE2, используя [подсети-«трубы»](pipe-subnet.md).

Учтите: здесь используется <ItemLink id="pattern_provider" />, так что схема рассчитана на встраивание в вашу систему [автокрафта](../ae2-mechanics/autocrafting.md). Если нужно просто автоматизировать процессоры отдельно, замените поставщик шаблонов ещё одной бочкой и кладите ингредиенты прямо в верхнюю бочку.

Схема заодно совместима с прошлыми версиями AE2: даже если у устройств (<ItemLink id="inscriber" />) есть стороны, подсети-«трубы» всё равно вставляют и забирают через нужные грани.

<GameScene zoom="4" interactive={true}>
  <ImportStructure src="../assets/assemblies/processor_automation.snbt" />

  <BoxAnnotation color="#dddddd" min="5 1 0" max="6 2 1" thickness=".05">
        (1) Поставщик шаблонов: в настройках по умолчанию, с нужными шаблонами обработки.

        <Row>
            ![Шаблон логического процессора](../assets/diagrams/logic_pattern_small.png) ![Шаблон вычислительного процессора](../assets/diagrams/calculation_pattern_small.png) ![Шаблон инженерного процессора](../assets/diagrams/engineering_pattern_small.png)
        </Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4.7 2 0" max="5 3 1" thickness=".05">
        (2) Шина хранения №1: в настройках по умолчанию.
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4 1 0" max="4.3 2 1" thickness=".05">
        (3) Шина экспорта №1: фильтр — кремний, 2 карты ускорения
        <Row><ItemImage id="silicon" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4 4 0" max="4.3 3 1" thickness=".05">
        (4) Шина экспорта №2: фильтр — золотой слиток, 2 карты ускорения
        <Row><ItemImage id="minecraft:gold_ingot" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4 5 0" max="4.3 4 1" thickness=".05">
        (5) Шина экспорта №3: фильтр — кристалл истинного кварца, 2 карты ускорения
        <Row><ItemImage id="certus_quartz_crystal" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4 6 0" max="4.3 5 1" thickness=".05">
        (6) Шина экспорта №4: фильтр — алмаз, 2 карты ускорения
        <Row><ItemImage id="minecraft:diamond" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2.3 3 0" max="2 2 1" thickness=".05">
        (7) Шина экспорта №5: фильтр — редстоуновая пыль, 2 карты ускорения
        <Row><ItemImage id="minecraft:redstone" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4 1 0" max="3 2 1" thickness=".05">
        (8) Вырезатель №1: в настройках по умолчанию. В нём кремниевый пресс и 4 карты ускорения
        <Row><ItemImage id="silicon_press" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4 3 0" max="3 4 1" thickness=".05">
        (9) Вырезатель №2: в настройках по умолчанию. В нём логический пресс и 4 карты ускорения
        <Row><ItemImage id="logic_processor_press" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4 4 0" max="3 5 1" thickness=".05">
        (10) Вырезатель №3: в настройках по умолчанию. В нём вычислительный пресс и 4 карты ускорения
        <Row><ItemImage id="calculation_processor_press" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="4 5 0" max="3 6 1" thickness=".05">
        (11) Вырезатель №4: в настройках по умолчанию. В нём инженерный пресс и 4 карты ускорения
        <Row><ItemImage id="engineering_processor_press" scale="2" /> <ItemImage id="speed_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2 2 0" max="1 3 1" thickness=".05">
        (12) Вырезатель №5: в настройках по умолчанию. В нём 4 карты ускорения
        <ItemImage id="speed_card" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2.7 2 0" max="3 1 1" thickness=".05">
        (13) Шина импорта №1: в настройках по умолчанию, 2 карты ускорения
        <ItemImage id="speed_card" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2.7 4 0" max="3 3 1" thickness=".05">
        (14) Шина импорта №2: в настройках по умолчанию, 2 карты ускорения
        <ItemImage id="speed_card" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2.7 5 0" max="3 4 1" thickness=".05">
        (15) Шина импорта №3: в настройках по умолчанию, 2 карты ускорения
        <ItemImage id="speed_card" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2.7 6 0" max="3 5 1" thickness=".05">
        (16) Шина импорта №4: в настройках по умолчанию, 2 карты ускорения
        <ItemImage id="speed_card" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2 3 0" max="1 3.3 1" thickness=".05">
        (17) Шина хранения №2: в настройках по умолчанию.
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2 1.7 0" max="1 2 1" thickness=".05">
        (18) Шина хранения №3: в настройках по умолчанию.
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1 2 0" max="0.7 3 1" thickness=".05">
        (19) Шина импорта №5: в настройках по умолчанию, 2 карты ускорения
        <ItemImage id="speed_card" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="5 0.7 0" max="6 1 1" thickness=".05">
        (20) Шина хранения №4: в настройках по умолчанию.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="3.3 2.7 0.3" max="3.7 3 0.7" thickness=".05">
        Кварцевое волокно питает все 3 вырезателя: вырезатели работают как кабели и передают энергию
  </BoxAnnotation>

<DiamondAnnotation pos="7 1.5 0.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="185" pitch="5" />
</GameScene>

## Настройки

* <ItemLink id="pattern_provider" /> (1) — в настройках по умолчанию, с нужными шаблонами (<ItemLink id="processing_pattern" />).

  ![Шаблон логического процессора](../assets/diagrams/logic_pattern.png) ![Шаблон вычислительного процессора](../assets/diagrams/calculation_pattern.png) ![Шаблон инженерного процессора](../assets/diagrams/engineering_pattern.png)

* Шины хранения (<ItemLink id="storage_bus" />; 2, 17, 18, 20) — в настройках по умолчанию.
* Шины экспорта (<ItemLink id="export_bus" />; 3–7) — с фильтром на нужный ингредиент. В каждой по 2 карты (<ItemLink id="speed_card" />).
    <Row>
      <ItemImage id="silicon" scale="2" />
      <ItemImage id="minecraft:gold_ingot" scale="2" />
      <ItemImage id="certus_quartz_crystal" scale="2" />
      <ItemImage id="minecraft:diamond" scale="2" />
      <ItemImage id="minecraft:redstone" scale="2" />
    </Row>
* Шины импорта (<ItemLink id="import_bus" />; 13–16, 19) — в настройках по умолчанию. В каждой по 2 карты (<ItemLink id="speed_card" />).
* Вырезатели (<ItemLink id="inscriber" />) — в настройках по умолчанию. В каждом нужный [пресс](../items-blocks-machines/presses.md) и 4 карты (<ItemLink id="speed_card" />).
   <Row>
     <ItemImage id="silicon_press" scale="2" />
     <ItemImage id="logic_processor_press" scale="2" />
     <ItemImage id="calculation_processor_press" scale="2" />
     <ItemImage id="engineering_processor_press" scale="2" />
   </Row>

## Как это работает

1. <ItemLink id="pattern_provider" /> заталкивает ингредиенты в бочку.
2. Первая [подсеть-«труба»](pipe-subnet.md) (оранжевая) забирает из бочки кремний, редстоуновую пыль и ингредиент нужного процессора (золотой слиток, кристалл истинного кварца или алмаз) и кладёт их в нужный вырезатель (<ItemLink id="inscriber" />).
3. Первые четыре вырезателя (<ItemLink id="inscriber" />) печатают <ItemLink id="printed_silicon" /> и <ItemLink id="printed_logic_processor" />, <ItemLink id="printed_calculation_processor" /> или <ItemLink id="printed_engineering_processor" />.
4. Вторая и третья [подсети-«трубы»](pipe-subnet.md) (зелёные) забирают отпечатанные схемы из первых четырёх вырезателей (<ItemLink id="inscriber" />) и кладут их в пятый, сборочный вырезатель (<ItemLink id="inscriber" />).
5. Пятый вырезатель (<ItemLink id="inscriber" />) собирает [процессор](../items-blocks-machines/processors.md).
6. Четвёртая [подсеть-«труба»](pipe-subnet.md) (фиолетовая) кладёт процессор в поставщик шаблонов, возвращая его в основную сеть.