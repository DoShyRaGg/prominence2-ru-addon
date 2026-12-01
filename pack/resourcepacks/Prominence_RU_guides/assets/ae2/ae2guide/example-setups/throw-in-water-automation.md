---
navigation:
  parent: example-setups/example-setups-index.md
  title: Автоматизация бросания в воду
  icon: fluix_crystal
---

# Автоматизация рецептов с бросанием в воду

Учтите: здесь используется <ItemLink id="pattern_provider" />, так что схема рассчитана на встраивание в вашу систему [автокрафта](../ae2-mechanics/autocrafting.md).

Некоторые рецепты требуют бросить предметы в воду (похожую установку можно использовать и для бросания в другие места). Это можно автоматизировать устройствами <ItemLink id="formation_plane" />, <ItemLink id="annihilation_plane" /> и вспомогательной обвязкой (по сути это 2 изменённые [подсети-«трубы»](pipe-subnet.md)).

Эта установка рассчитана на работу вместе с [автоматизацией зарядника](charger-automation.md), которая поставляет предметы <ItemLink id="charged_certus_quartz_crystal" />.

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/throw_in_water.snbt" />

<BoxAnnotation color="#dddddd" min="2 0 1" max="3 1 2">
        (1) Поставщик шаблонов: в настройках по умолчанию, с нужными шаблонами обработки.

        ![Шаблон флюиса](../assets/diagrams/fluix_pattern_small.png) ![Шаблон потресканного цветущего блока](../assets/diagrams/flawed_budding_pattern_small.png)
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1.7 0 1" max="2 1 2">
        (2) Интерфейс: в настройках по умолчанию.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 .7 1" max="2 1 2">
        (3) Плоскость формирования: настроена выбрасывать входящее как предметы.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 2 1" max="2 2.3 2">
        (4) Плоскость уничтожения: настроек нет.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="2 1 1" max="3 1.3 2">
        (5) Шина хранения: фильтр — результаты шаблонов
        <Row><ItemImage id="fluix_crystal" scale="2" /><BlockImage id="flawless_budding_quartz" scale="2" /></Row>
  </BoxAnnotation>

<DiamondAnnotation pos="3.9 0.5 1.5" color="#00ff00">
        К основной сети и автоматизации зарядника
        <GameScene zoom="3" background="transparent">
          <ImportStructure src="../assets/assemblies/charger_automation.snbt" />
          <IsometricCamera yaw="195" pitch="30" />
        </GameScene>
    </DiamondAnnotation>

  <IsometricCamera yaw="180" pitch="0" />
</GameScene>

## Настройки и шаблоны

* <ItemLink id="pattern_provider" /> (1) — в настройках по умолчанию, с нужными шаблонами (<ItemLink id="processing_pattern" />)
  * Для предмета <ItemLink id="fluix_crystal" /> отлично подходит стандартный рецепт из JEI/REI:

    ![Шаблон флюиса](../assets/diagrams/fluix_pattern.png)

  * Для предмета <ItemLink id="flawed_budding_quartz" /> лучше всего делать его прямо из предмета <ItemLink id="quartz_block" /> — так не будет проблем, когда вход одного рецепта является выходом другого и шина хранения не может их отфильтровать:

    ![Шаблон потресканного цветущего блока](../assets/diagrams/flawed_budding_pattern.png)

* <ItemLink id="interface" /> (2) — в настройках по умолчанию.
* <ItemLink id="formation_plane" /> (3) настроена выбрасывать входящее как предметы.
* <ItemLink id="annihilation_plane" /> (4) не имеет настроек.
* <ItemLink id="storage_bus" /> (5) — с фильтром на результаты шаблонов.

## Как это работает

1.  <ItemLink id="pattern_provider" /> заталкивает ингредиенты в <ItemLink id="interface" /> сбоку от себя, в зелёной подсети
2.  Интерфейс (по умолчанию настроенный ничего не хранить) пытается отправить содержимое в [сетевое хранилище](../ae2-mechanics/import-export-storage.md)
3.  Единственное хранилище в зелёной подсети — <ItemLink id="formation_plane" />, которая выбрасывает полученные предметы в воду
4.  <ItemLink id="annihilation_plane" /> в оранжевой подсети пытается подобрать только что выброшенные предметы, но не может: <ItemLink id="storage_bus" /> на поставщике шаблонов (единственное хранилище в оранжевой подсети) принимает только результаты возможных рецептов
5.  Предметы превращаются прямо в мире.
6.  Теперь плоскость уничтожения может подобрать предметы перед собой, ведь шина хранения может их принять.
7.  Шина хранения кладёт получившиеся предметы в поставщик шаблонов, возвращая их в сеть.
