---
navigation:
    parent: epp_intro/epp_intro-index.md
    title: МЭ-консервировщик
    icon: extendedae:caner
categories:
- extended devices
item_ids:
- extendedae:caner
---

# МЭ-консервировщик

<BlockImage id="extendedae:caner" scale="8"></BlockImage>

МЭ-консервировщик — машина, которая «консервирует» всякое: жидкости, газы Mekanism, ману Botania и даже энергию!

В первый слот кладётся то, чем наполнять, во второй — то, что нужно наполнить.

Для работы ему нужна энергия: каждая операция стоит 80 AE.

![GUI](../pic/caner_gui.png)

По умолчанию он наполняет только жидкостями; для остального нужно установить соответствующий аддон.

### Поддерживаемые аддоны:
- Applied Flux
- Applied Mekanistics
- Applied Botanics Addon

## Автокрафт с МЭ-консервировщиком

Принимать энергию и подключаться к сети могут только верхняя и нижняя стороны.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../structure/caner_example.snbt"></ImportStructure>
</GameScene>

Простая схема с МЭ-консервировщиком. Получив ингредиенты из <ItemLink id="ae2:pattern_provider" />, консервировщик сам выталкивает наполненный предмет.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../structure/caner_auto.snbt"></ImportStructure>
</GameScene>

В шаблоне должно быть только то, чем наполнять, и ёмкость, которую нужно наполнить. Несколько примеров:

Наполнить ведро водой:

![P1](../pic/fill_water.png)

Зарядить энергетический планшет (нужен Applied Flux):

![P1](../pic/fill_energy.png)


## Расконсервирование

В режиме опустошения МЭ-консервировщик умеет и сливать содержимое из ёмкостей. Для этого поменяйте местами входы и выходы в шаблоне.
