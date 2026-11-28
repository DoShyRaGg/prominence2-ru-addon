---
navigation:
  parent: example-setups/example-setups-index.md
  title: Генератор булыжника с саморегуляцией
  icon: minecraft:cobblestone
---

# Генератор булыжника с саморегуляцией

Автоматизировать генератор булыжника просто: направьте <ItemLink id="annihilation_plane" /> на обычный ванильный генератор булыжника. Однако со временем он забьёт сеть булыжником, так что нужна регуляция.

Из-за того, как работают плоскости уничтожения (они ведут себя как шины импорта, <ItemLink id="import_bus" />), нельзя просто направить <ItemLink id="level_emitter" /> на <ItemLink id="export_bus" /> с картой (<ItemLink id="redstone_card" />): напрямую из импорта в экспорт без хранилища между ними не получится. Придётся пойти в обход.

Шины-переключатели (<ItemLink id="toggle_bus" />) позволяют подключать и отключать части сети сигналом редстоуна, но при этом сеть каждый раз перезагружается. Обойти это просто: поставьте шину-переключатель в [подсеть](../ae2-mechanics/subnetworks.md), чтобы перезагружалась только подсеть.

Можно сделать автономную [подсеть](../ae2-mechanics/subnetworks.md) из устройств <ItemLink id="annihilation_plane" /> и <ItemLink id="storage_bus" />, которая выталкивает в <ItemLink id="interface" /> основной сети. Шина-переключатель подключает и отключает подсеть от устройства <ItemLink id="quartz_fiber" />, обесточивая плоскости.

<GameScene zoom="4" interactive={true}>
  <ImportStructure src="../assets/assemblies/regulated_cobble_gen.snbt" />

<BoxAnnotation color="#dddddd" min="3 2 2" max="7 2.3 3">
        (1) Плоскости уничтожения: настроек нет, но их можно зачаровать на «Эффективность» и «Прочность», чтобы снизить энергопотребление.
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2 2 2" max="2.3 3 3">
        (2) Шина хранения: в настройках по умолчанию.
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2.3 2.3 2" max="2.7 2.7 2.3">
        (3) Шина-переключатель: очень важно, чтобы она стояла в подсети, а не в основной сети.
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2.3 3 2.3" max="2.7 3.3 2.7">
        (4) Излучатель уровня: настроен на булыжник и нужное количество, режим «Сигнал, когда уровень ниже предела».
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1 2 3" max="2 3 2">
        (5) Интерфейс: в настройках по умолчанию.
  </BoxAnnotation>

<DiamondAnnotation pos="0 2.5 1.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

<DiamondAnnotation pos="5 1.5 3.5" color="#00ff00">
        Затопленные ступеньки не дают воде растекаться и превращать лаву в обсидиан.
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

* Плоскости (<ItemLink id="annihilation_plane" />, 1) не имеют настроек, но их можно зачаровать на «Эффективность» и «Прочность», чтобы снизить энергопотребление.
* <ItemLink id="storage_bus" /> (2) — в настройках по умолчанию.
* <ItemLink id="toggle_bus" /> (3) должна стоять со стороны подсети относительно кварцевого волокна, а не основной сети, иначе основная сеть будет перезагружаться при каждом переключении.
* <ItemLink id="level_emitter" /> (4) настроен на нужный предмет и количество, режим «Сигнал, когда уровень ниже предела».
* <ItemLink id="interface" /> (5) — в настройках по умолчанию.

## Как это работает

1. Генератор булыжника делает булыжник.
2. Плоскости (<ItemLink id="annihilation_plane" />) ломают булыжник. 
3. <ItemLink id="storage_bus" /> кладёт булыжник в <ItemLink id="interface" />, отправляя его в основную сеть.
4. Когда булыжника в основной сети становится больше заданного, <ItemLink id="level_emitter" /> перестаёт подавать сигнал и выключает <ItemLink id="toggle_bus" />.
5. Подсеть обесточивается, и плоскости уничтожения перестают работать.
