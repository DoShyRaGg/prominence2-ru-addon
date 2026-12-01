---
navigation:
  parent: example-setups/example-setups-index.md
  title: Поддержание запасов интерфейсом
  icon: interface
---

# Поддержание запасов интерфейсом

Можно спросить: «Как держать в запасе определённое количество разных предметов, докрафчивая их по мере надобности?»

Один из вариантов — устройства <ItemLink id="interface" /> и <ItemLink id="crafting_card" />, автоматически заказывающие новые предметы через [автокрафт](../ae2-mechanics/autocrafting.md) сети. Эта схема лучше подходит для поддержания небольшого запаса множества разных предметов.

Демонстрационная установка урезана, чтобы не быть слишком широкой; оптимальнее всего, скорее всего, поставить 4 устройства <ItemLink id="interface" /> и 4 устройства <ItemLink id="storage_bus" />, чтобы задействовать все 8 [каналов](../ae2-mechanics/channels.md) обычного [кабеля](../items-blocks-machines/cables.md).

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/interface_autostocking.snbt" />

<BoxAnnotation color="#dddddd" min="0 0 0" max="2 1 1">
        (1) Интерфейсы: настроены держать в себе нужные предметы. В них карты изготовления.
        <ItemImage id="crafting_card" scale="2" />
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="0 1 0" max="2 1.3 1">
        (2) Шины хранения: «Режим ввода/вывода» — «Только извлекать».
  </BoxAnnotation>

<DiamondAnnotation pos="4 0.5 0.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

* Каждый <ItemLink id="interface" /> (1) настроен держать в себе нужные предметы: нажмите нужным предметом по верхнему слоту или перетащите его туда из JEI, затем нажмите на значок гаечного ключа над слотами, чтобы задать количество. В них установлены карты (<ItemLink id="crafting_card" />).
* В каждой <ItemLink id="storage_bus" /> (2) «Режим ввода/вывода» установлен на «Только извлекать».

## Как это работает

1. Если <ItemLink id="interface" /> не может получить из [сетевого хранилища](../ae2-mechanics/import-export-storage.md) достаточно настроенного предмета (и в нём есть <ItemLink id="crafting_card" />), он попросит [автокрафт](../ae2-mechanics/autocrafting.md) сети изготовить ещё.
2. Шины хранения (<ItemLink id="storage_bus" />) дают сети доступ к содержимому интерфейсов.