---
navigation:
    parent: epp_intro/epp_intro-index.md
    title: Пороговый МЭ-излучатель уровня
    icon: extendedae:threshold_level_emitter
categories:
- extended devices
item_ids:
- extendedae:threshold_level_emitter
---

# Пороговый МЭ-излучатель уровня

<GameScene zoom="8" background="transparent">
  <ImportStructure src="../structure/cable_threshold_level_emitter.snbt"></ImportStructure>
</GameScene>

Работает как RS-триггер: выключает сигнал редстоуна, когда количество предмета в сети опускается ниже нижнего порога, и включает, когда оно превышает верхний.

Например, пусть нижний порог равен 100, а верхний — 150.

Сначала сеть пуста, поэтому излучатель не активен.

Когда количество предмета растёт и превышает 150, излучатель начинает подавать сигнал редстоуна.

Когда количество снижается и падает ниже 150, излучатель всё ещё подаёт сигнал.

И лишь когда количество опускается ниже 100, излучатель выключается.
