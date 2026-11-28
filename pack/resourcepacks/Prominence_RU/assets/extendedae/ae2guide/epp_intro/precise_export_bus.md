---
navigation:
    parent: epp_intro/epp_intro-index.md
    title: Точная МЭ-шина экспорта
    icon: extendedae:precise_export_bus
categories:
- extended devices
item_ids:
- extendedae:precise_export_bus
---

# Точная МЭ-шина экспорта

<GameScene zoom="8" background="transparent">
  <ImportStructure src="../structure/cable_precise_export_bus.snbt"></ImportStructure>
</GameScene>

Точная МЭ-шина экспорта выгружает предметы/жидкости строго заданными порциями — и только если контейнер может принять всю порцию целиком.

## Пример

![GUI](../pic/pre_bus_gui1.png)

Здесь за одну операцию выгружается 3 булыжника. Если булыжника в сети меньше 3, выгрузка прекращается.

![GUI](../pic/pre_bus_gui2.png)

Выгрузка прекращается и тогда, когда целевой контейнер не может вместить всю порцию. В сундук влезает лишь ещё 2 булыжника, поэтому шина экспорта останавливается.
