---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Ячейки хранения
  icon: item_storage_cell_1k
  position: 410
categories:
- tools
item_ids:
- ae2:item_cell_housing
- ae2:fluid_cell_housing
- ae2:cell_component_1k
- ae2:cell_component_4k
- ae2:cell_component_16k
- ae2:cell_component_64k
- ae2:cell_component_256k
- ae2:item_storage_cell_1k
- ae2:item_storage_cell_4k
- ae2:item_storage_cell_16k
- ae2:item_storage_cell_64k
- ae2:item_storage_cell_256k
- ae2:fluid_storage_cell_1k
- ae2:fluid_storage_cell_4k
- ae2:fluid_storage_cell_16k
- ae2:fluid_storage_cell_64k
- ae2:fluid_storage_cell_256k
---

# Ячейки хранения

<Column>
  <Row>
    <ItemImage id="item_storage_cell_1k" scale="4" />

    <ItemImage id="item_storage_cell_4k" scale="4" />

    <ItemImage id="item_storage_cell_16k" scale="4" />

    <ItemImage id="item_storage_cell_64k" scale="4" />

    <ItemImage id="item_storage_cell_256k" scale="4" />
  </Row>

  <Row>
    <ItemImage id="fluid_storage_cell_1k" scale="4" />

    <ItemImage id="fluid_storage_cell_4k" scale="4" />

    <ItemImage id="fluid_storage_cell_16k" scale="4" />

    <ItemImage id="fluid_storage_cell_64k" scale="4" />

    <ItemImage id="fluid_storage_cell_256k" scale="4" />
  </Row>
</Column>

Ячейки хранения — один из основных способов хранения в Applied Energistics. Их вставляют в устройства <ItemLink id="drive" /> или <ItemLink id="chest" />.

Что такое ёмкость в байтах и типах, объяснено в разделе [«Байты и типы»](../ae2-mechanics/bytes-and-types.md).

Компонент хранения можно извлечь из корпуса пустой ячейки, нажав Shift+ПКМ с ячейкой в руке.

## Вместимость при разном числе типов

[Начальная стоимость типов](../ae2-mechanics/bytes-and-types.md) такова, что ячейка с 1 типом вмещает вдвое больше, чем ячейка со всеми 63 занятыми типами.

| Ячейка | Общая вместимость при 1 типе | Общая вместимость при 63 типах |
| ---------------------------------------- | ----------------------------------------: | ------------------------------------------: |
| <ItemLink id="item_storage_cell_1k" />   |                                     8,128 |                                       4,160 |
| <ItemLink id="item_storage_cell_4k" />   |                                    32,512 |                                      16,640 |
| <ItemLink id="item_storage_cell_16k" />  |                                   130,048 |                                      66,560 |
| <ItemLink id="item_storage_cell_64k" />  |                                   520,192 |                                     266,240 |
| <ItemLink id="item_storage_cell_256k" /> |                                 2,080,768 |                                   1,064,960 |


## Разметка

Ячейки можно отфильтровать, чтобы они принимали только определённые предметы, — так же, как шины хранения (<ItemLink id="storage_bus" />). Делается это в устройстве <ItemLink id="cell_workbench" />.

Предметы можно перетащить в слоты из JEI/REI, даже если у вас их нет.

## Улучшения

Ячейки хранения поддерживают следующие [улучшения](upgrade_cards.md), вставляемые через <ItemLink id="cell_workbench" />:

*   <ItemLink id="fuzzy_card" /> (недоступна для жидкостных ячеек) — позволяет размечать ячейку по степени износа и/или игнорировать NBT предметов
*   <ItemLink id="inverter_card" /> — превращает белый список фильтра в чёрный
*   <ItemLink id="equal_distribution_card" /> — выделяет каждому типу одинаковый объём байтов ячейки, так что один тип не может занять всю ячейку
*   <ItemLink id="void_card" /> — уничтожает вставляемые предметы, если ячейка заполнена (или заполнено место, выделенное этому типу, при карте равномерного распределения); полезно, чтобы фермы не забивались. Не забудьте её разметить!
*   В переносные ячейки можно вставить <ItemLink id="energy_card" />, чтобы увеличить ёмкость батареи

## Окраска

Переносные ячейки для предметов и жидкостей можно красить, как кожаную броню, скрафтив их с красителями.

# Корпуса

Ячейку можно сделать из компонента хранения и корпуса или по рецепту корпуса вокруг компонента хранения:

<Row>
  <Recipe id="network/cells/item_storage_cell_1k" />

  <Recipe id="network/cells/item_storage_cell_1k_storage" />
</Row>

Сами корпуса крафтятся так:

<Row>
  <RecipeFor id="item_cell_housing" />

  <RecipeFor id="fluid_cell_housing" />
</Row>

# Компоненты хранения

Компоненты хранения — сердце всех ячеек AE2: они определяют вместимость. Каждый следующий уровень вчетверо вместительнее и стоит 3 компонента предыдущего.

<Column>
  <Row>
    <RecipeFor id="cell_component_1k" />

    <RecipeFor id="cell_component_4k" />

    <RecipeFor id="cell_component_16k" />
  </Row>

  <Row>
    <RecipeFor id="cell_component_64k" />

    <RecipeFor id="cell_component_256k" />
  </Row>
</Column>

# Ячейки хранения предметов

Ячейки хранения предметов вмещают до 63 разных типов предметов и бывают всех стандартных размеров.

<Column>
  <Row>
    <Recipe id="network/cells/item_storage_cell_1k_storage" />

    <Recipe id="network/cells/item_storage_cell_4k_storage" />

    <Recipe id="network/cells/item_storage_cell_16k_storage" />
  </Row>

  <Row>
    <Recipe id="network/cells/item_storage_cell_64k_storage" />

    <Recipe id="network/cells/item_storage_cell_256k_storage" />
  </Row>
</Column>

## Переносное хранилище предметов

Это как крошечный <ItemLink id="chest" /> в кармане или своего рода рюкзак. Заряжать их можно в устройстве <ItemLink id="charger" />

В отличие от обычных ячеек хранения, у них с ростом ёмкости в байтах число типов, наоборот, *уменьшается*, а общая ёмкость в байтах вдвое меньше.

Кроме карт улучшений, доступных всем ячейкам, в них можно вставлять <ItemLink id="energy_card" />, чтобы улучшить внутреннюю батарею.

<Column>
  <Row>
    <RecipeFor id="portable_item_cell_1k" />

    <RecipeFor id="portable_item_cell_4k" />

    <RecipeFor id="portable_item_cell_16k" />
  </Row>

  <Row>
    <RecipeFor id="portable_item_cell_64k" />

    <RecipeFor id="portable_item_cell_256k" />
  </Row>
</Column>

# Ячейки хранения жидкостей

Ячейки хранения жидкостей вмещают до 5 разных типов жидкостей и бывают всех стандартных размеров.

<Column>
  <Row>
    <Recipe id="network/cells/fluid_storage_cell_1k_storage" />

    <Recipe id="network/cells/fluid_storage_cell_4k_storage" />

    <Recipe id="network/cells/fluid_storage_cell_16k_storage" />
  </Row>

  <Row>
    <Recipe id="network/cells/fluid_storage_cell_64k_storage" />

    <Recipe id="network/cells/fluid_storage_cell_256k_storage" />
  </Row>
</Column>

## Переносное хранилище жидкостей

Это как крошечный <ItemLink id="chest" /> в кармане или своего рода рюкзак. Заряжать их можно в устройстве <ItemLink id="charger" />

В отличие от обычных ячеек хранения, у них с ростом ёмкости в байтах число типов, наоборот, *уменьшается*, а общая ёмкость в байтах вдвое меньше.

Кроме карт улучшений, доступных всем ячейкам, в них можно вставлять <ItemLink id="energy_card" />, чтобы улучшить внутреннюю батарею.

<Column>
  <Row>
    <RecipeFor id="portable_fluid_cell_1k" />

    <RecipeFor id="portable_fluid_cell_4k" />

    <RecipeFor id="portable_fluid_cell_16k" />
  </Row>

  <Row>
    <RecipeFor id="portable_fluid_cell_64k" />

    <RecipeFor id="portable_fluid_cell_256k" />
  </Row>
</Column>

# Творческие ячейки для предметов и жидкостей

<Row>
  <ItemImage id="creative_item_cell" scale="2" />

  <ItemImage id="creative_fluid_cell" scale="2" />
</Row>

Творческие ячейки для предметов и жидкостей **не дают бесконечного хранилища**. Вместо этого они служат бесконечным источником и стоком того предмета или жидкости, на которые их [разметили](cell_workbench.md).
