---
navigation:
  parent: example-setups/example-setups-index.md
  title: Поддержание запаса излучателем уровня
  icon: level_emitter
---

# Поддержание запаса излучателем уровня

Можно спросить: «Как держать в запасе определённое количество предмета, докрафчивая его по мере надобности?»

Один из вариантов — устройства <ItemLink id="export_bus" />, <ItemLink id="level_emitter" /> и <ItemLink id="crafting_card" />, автоматически заказывающие новые предметы через [автокрафт](../ae2-mechanics/autocrafting.md) сети. Эта схема подходит для поддержания большого запаса одного предмета.

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/level_emitter_autostocking.snbt" />

  <BoxAnnotation color="#dddddd" min="1 1 0" max="2 1.3 1">
        (1) Шина экспорта: фильтр — нужный предмет. В ней редстоуновая карта и карта изготовления. «Режим красного камня» — «Активируется сигналом», «Поведение изготовления» — «Не использовать запасы».
        <Row><ItemImage id="redstone_card" scale="2" /> <ItemImage id="crafting_card" scale="2" /></Row>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="0.7 1 0" max="1 2 1">
        (2) Излучатель уровня: настроен на нужный предмет и количество, режим «Сигнал, когда уровень ниже предела».
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1 0 0" max="2 1 1">
        (3) Интерфейс: в настройках по умолчанию.
  </BoxAnnotation>

<DiamondAnnotation pos="4 0.5 0.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

* <ItemLink id="export_bus" /> (1) — с фильтром на нужный предмет. В ней установлены <ItemLink id="redstone_card" /> и <ItemLink id="crafting_card" />. «Режим красного камня» — «Активируется сигналом», «Поведение изготовления» — «Не использовать запасы».
* <ItemLink id="level_emitter" /> (2) настроен на нужный предмет и количество, режим «Сигнал, когда уровень ниже предела».
* <ItemLink id="interface" /> (3) — в настройках по умолчанию.

## Как это работает

1. Если нужного предмета в [сетевом хранилище](../ae2-mechanics/import-export-storage.md) меньше, чем задано в устройстве <ItemLink id="level_emitter" />, оно подаёт сигнал редстоуна.
2. Получив сигнал редстоуна (и благодаря предмету <ItemLink id="crafting_card" /> и настройке «не использовать запасы»), <ItemLink id="export_bus" /> просит [автокрафт](../ae2-mechanics/autocrafting.md) сети изготовить ещё нужного предмета, а затем выгружает его.
3. Когда в <ItemLink id="interface" /> заталкивают предмет (а его внутренний инвентарь ни на что не настроен), он отправляет этот предмет в сетевое хранилище.