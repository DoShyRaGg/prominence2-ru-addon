---
navigation:
    parent: epp_intro/epp_intro-index.md
    title: Беспроводной МЭ-коннектор
    icon: extendedae:wireless_connect
categories:
- extended devices
item_ids:
- extendedae:wireless_connect
- extendedae:wireless_tool
---

# Беспроводной МЭ-коннектор

<Row gap="20">
<BlockImage id="extendedae:wireless_connect" scale="6"></BlockImage>
<ItemImage id="extendedae:wireless_tool" scale="6"></ItemImage>
</Row>

Беспроводной МЭ-коннектор, как и <ItemLink id="ae2:quantum_link" />, связывает две сети, но на ограниченное расстояние и не между измерениями.

## Связывание беспроводных коннекторов

Нажмите набором беспроводной настройки МЭ по двум коннекторам, которые нужно связать, — и они соединятся.

Shift+ПКМ сбрасывает текущую настройку набора беспроводной настройки МЭ.

Когда связь успешно установлена, текстура беспроводного МЭ-коннектора меняется.

Несвязанные беспроводные МЭ-коннекторы

<GameScene zoom="5" background="transparent">
  <ImportStructure src="../structure/wireless_connector_off.snbt"></ImportStructure>
</GameScene>

Связанные беспроводные МЭ-коннекторы

<GameScene zoom="5" background="transparent">
  <ImportStructure src="../structure/wireless_connector_on.snbt"></ImportStructure>
</GameScene>

## Цвет

Беспроводные коннекторы можно красить, как кабели; соединяются они только с кабелями и коннекторами того же цвета.

Чтобы покрасить коннектор, нужен <ItemLink id="ae2:color_applicator" />.

Так что беспроводные коннекторы можно расставить, например, так:

<GameScene zoom="3" background="transparent" interactive={true}>
  <ImportStructure src="../structure/wireless_connector_setup.snbt"></ImportStructure>
</GameScene>


## Энергопотребление

Чем дальше друг от друга беспроводные МЭ-коннекторы, тем больше энергии они тратят. Зависимость расхода от расстояния нелинейная, так что на большом расстоянии затраты могут стать очень высокими.

Сэкономить энергию поможет <ItemLink id="ae2:energy_card" />: каждая карта снижает расход на 10%.

