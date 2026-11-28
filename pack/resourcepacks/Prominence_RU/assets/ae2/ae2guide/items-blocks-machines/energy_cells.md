---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Энергохранилища
  icon: energy_cell
  position: 110
categories:
- network infrastructure
item_ids:
- ae2:energy_cell
- ae2:dense_energy_cell
- ae2:creative_energy_cell
---

# Энергохранилища

<Row gap="20">
  <BlockImage id="energy_cell" scale="8" p:fullness="4" />

  <BlockImage id="dense_energy_cell" scale="8" p:fullness="4" />

  <BlockImage id="creative_energy_cell" scale="8" />
</Row>

Энергохранилища увеличивают запас [энергии](../ae2-mechanics/energy.md) сети. Небольшой буфер сглаживает скачки потребления при вставке или извлечении большого количества предметов, а большой запас позволяет сети работать, пока энергия не вырабатывается (например, ночью с солнечными панелями), или выдерживать огромное мгновенное потребление [пространственного хранилища](../ae2-mechanics/spatial-io.md).

## Шкалы заполнения

<Row>
<BlockImage id="energy_cell" scale="4" p:fullness="0" />
<BlockImage id="energy_cell" scale="4" p:fullness="1" />
<BlockImage id="energy_cell" scale="4" p:fullness="2" />
<BlockImage id="energy_cell" scale="4" p:fullness="3" />
<BlockImage id="energy_cell" scale="4" p:fullness="4" />
</Row>

Полоски сбоку на энергохранилище показывают, сколько в нём энергии.

*   0 — заряд ниже 25%
*   1 — заряд от 25% до 50%
*   2 — заряд от 50% до 75%
*   3 — заряд от 75% до 99%
*   4 — заряд выше 99%

## Виды энергохранилищ

*   <ItemLink id="energy_cell" /> вмещает 200k AE — для большинства случаев хватит и одного: оно легко сглаживает скачки потребления при обычной работе сети.
*   <ItemLink id="dense_energy_cell" /> вмещает 1,6M AE — оно нужно, если сеть должна работать на запасённой энергии или выдерживать огромное мгновенное потребление больших установок [пространственного хранилища](../ae2-mechanics/spatial-io.md).
*   <ItemLink id="creative_energy_cell" /> — творческий предмет для тестов, дающий БЕЗГРАНИЧНУЮ МОООЩЬ или что-то в этом роде.

## Рецепты

<Row>
  <RecipeFor id="energy_cell" />

  <RecipeFor id="dense_energy_cell" />
</Row>
