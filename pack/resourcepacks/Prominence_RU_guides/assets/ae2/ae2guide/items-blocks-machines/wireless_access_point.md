---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Беспроводная точка доступа
  icon: wireless_access_point
  position: 210
categories:
- devices
item_ids:
- ae2:wireless_booster
- ae2:wireless_access_point
---

# Беспроводная точка доступа

<BlockImage id="wireless_access_point" p:state="has_channel" scale="8" />

Даёт беспроводной доступ через <ItemLink id="wireless_terminal" />. Дальность и энергопотребление зависят от числа установленных усилителей (<ItemLink id="wireless_booster" />).

В сети может быть сколько угодно беспроводных точек доступа с любым числом усилителей (<ItemLink id="wireless_booster" />) в каждой, так что можно оптимизировать расход энергии и дальность, меняя схему.

Нужен [канал](../ae2-mechanics/channels.md).

Также используется для привязки [беспроводных терминалов](wireless_terminals.md)

# Беспроводной усилитель

<ItemImage id="wireless_booster" scale="2" />

Увеличивает дальность беспроводной точки доступа.

## Рецепты

<RecipeFor id="wireless_access_point" />

<RecipeFor id="wireless_booster" />
