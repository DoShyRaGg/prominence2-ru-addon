---
navigation:
    parent: epp_intro/epp_intro-index.md
    title: Пороговая МЭ-шина экспорта
    icon: extendedae:threshold_export_bus
categories:
- extended devices
item_ids:
- extendedae:threshold_export_bus
---

# Пороговая МЭ-шина экспорта

<GameScene zoom="8" background="transparent">
  <ImportStructure src="../structure/cable_threshold_export_bus.snbt"></ImportStructure>
</GameScene>

Пороговая МЭ-шина экспорта срабатывает, когда количество предмета в МЭ-сети выше или ниже порога.

## Пример

![GUI](../pic/thr_bus_gui1.png)

Порог меди здесь равен 128, поэтому медь выгружается, когда её в сети больше 128.

![GUI](../pic/thr_bus_gui2.png)

Порог тот же, но режим — «НИЖЕ»: медь выгружается, когда её в сети меньше 128.