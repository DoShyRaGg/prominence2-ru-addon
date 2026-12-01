---
navigation:
  parent: example-setups/example-setups-index.md
  title: Подсеть-«труба» для предметов и жидкостей
  icon: storage_bus
---

# Подсеть-«труба» для предметов и жидкостей

Простой способ сымитировать трубу для предметов и/или жидкостей с помощью [устройств](../ae2-mechanics/devices.md) AE2 — пригодится везде, где нужна такая труба. В том числе для возврата результата изготовления в <ItemLink id="pattern_provider" />.

Обычно это делают одним из двух способов:

## Шина импорта -> шина хранения

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/import_storage_pipe.snbt" />

<BoxAnnotation color="#dddddd" min="3.7 0 0" max="4 1 1">
        (1) Шина импорта: можно поставить фильтр.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 0 0" max="1.3 1 1">
        (2) Шина хранения: можно поставить фильтр. Она (и другие шины хранения, которые должны быть получателями) должна быть единственным хранилищем в сети.
  </BoxAnnotation>

<DiamondAnnotation pos="4.5 0.5 0.5" color="#00ff00">
        Источник
    </DiamondAnnotation>

<DiamondAnnotation pos="0.5 0.5 0.5" color="#00ff00">
        Получатель
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

<ItemLink id="import_bus" /> (1) на инвентаре-источнике импортирует предметы или жидкость и пытается положить их в [сетевое хранилище](../ae2-mechanics/import-export-storage.md). Поскольку единственное хранилище в сети — <ItemLink id="storage_bus" /> (2) (поэтому это подсеть, а не часть основной сети), предметы или жидкость попадают в инвентарь-получатель — то есть переносятся. Энергия подаётся через <ItemLink id="quartz_fiber" />. На шину импорта и шину хранения можно поставить фильтры; без фильтров установка переносит всё, до чего может дотянуться. Работает она и с несколькими шинами импорта и хранения.

## Шина хранения -> шина экспорта

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/storage_export_pipe.snbt" />

<BoxAnnotation color="#dddddd" min="3.7 0 0" max="4 1 1">
        (1) Шина хранения: можно поставить фильтр. Она (и другие шины хранения, которые должны быть источниками) должна быть единственным хранилищем в сети.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 0 0" max="1.3 1 1">
        (2) Шина экспорта: фильтр обязателен.
  </BoxAnnotation>

<DiamondAnnotation pos="4.5 0.5 0.5" color="#00ff00">
        Источник
    </DiamondAnnotation>

<DiamondAnnotation pos="0.5 0.5 0.5" color="#00ff00">
        Получатель
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

<ItemLink id="export_bus" /> на инвентаре-получателе пытается забрать из [сетевого хранилища](../ae2-mechanics/import-export-storage.md) предметы из своего фильтра. Поскольку единственное хранилище в сети — <ItemLink id="storage_bus" /> (поэтому это подсеть, а не часть основной сети), предметы или жидкость забираются из инвентаря-источника — то есть переносятся. Энергия подаётся через <ItemLink id="quartz_fiber" />. Шина экспорта без фильтра не работает, так что и установка работает, только если на шине экспорта стоит фильтр. Работает она и с несколькими шинами хранения и экспорта.

## Установка, которая не работает (шина импорта -> шина экспорта)

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/import_export_pipe.snbt" />

<BoxAnnotation color="#dd3333" min="3.7 0 0" max="4 1 1">
        Шина импорта: в сети нет хранилища, поэтому импортировать некуда.
  </BoxAnnotation>

<BoxAnnotation color="#dd3333" min="1 0 0" max="1.3 1 1">
        (2) Шина экспорта: в сети нет хранилища, поэтому экспортировать нечего.
  </BoxAnnotation>

<DiamondAnnotation pos="4.5 0.5 0.5" color="#ff0000">
        Источник
    </DiamondAnnotation>

<DiamondAnnotation pos="0.5 0.5 0.5" color="#ff0000">
        Получатель
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Установка из одних только шин импорта и экспорта работать не будет. Шина импорта попытается забрать предметы или жидкость из источника и положить в сетевое хранилище, а шина экспорта — забрать из сетевого хранилища и положить в получатель. Но поскольку в этой сети **нет хранилища**, шина импорта не может импортировать, а шина экспорта — экспортировать, и ничего не происходит.

## Ввод и вывод через одну грань

Допустим, у вас есть машина, которая принимает вход и отдаёт выход через одну и ту же грань (например, <ItemLink id="charger" />). Совместив оба способа подсети-«трубы», можно и загружать ингредиенты, и забирать результат:

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/import_storage_export_pipe.snbt" />

<BoxAnnotation color="#dddddd" min="4 1 1" max="5 1.3 2">
        (1) Шина импорта: можно поставить фильтр.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="2 1 1" max="3 1.3 2">
        (2) Шина хранения: можно поставить фильтр. Она (и другие шины хранения, через которые нужно загружать и забирать предметы) должна быть единственным хранилищем в сети.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="2 0 1" max="3 1 2">
        (3) То, куда загружаем и откуда забираем: в данном случае зарядник.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="0 1 1" max="1 1.3 2">
        (4) Шина экспорта: фильтр обязателен.
  </BoxAnnotation>

<DiamondAnnotation pos="4.5 0.5 1.5" color="#00ff00">
        Источник
    </DiamondAnnotation>

<DiamondAnnotation pos="0.5 0.5 1.5" color="#00ff00">
        Получатель
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Интерфейсы

Оказывается, помещают предметы в [сетевое хранилище](../ae2-mechanics/import-export-storage.md) и забирают из него не только шины импорта и экспорта, но и другие [устройства](../ae2-mechanics/devices.md)! Здесь нас интересует <ItemLink id="interface" />. Если вставить в интерфейс предмет, который он не настроен держать, интерфейс отправит его в сетевое хранилище — этим можно воспользоваться так же, как трубой «шина импорта -> шина хранения». Если настроить интерфейс держать какой-то предмет, он будет забирать его из сетевого хранилища — как труба «шина хранения -> шина экспорта». Интерфейс можно настроить держать одни предметы и не держать другие — так можно удалённо загружать и забирать предметы через шины хранения, если вам это зачем-то нужно.

<GameScene zoom="6" background="transparent">
<ImportStructure src="../assets/assemblies/interface_pipes.snbt" />

<BoxAnnotation color="#dddddd" min="3.7 0 0" max="4 1 1">
        Интерфейс
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 0 0" max="1.3 1 1">
        Шина хранения
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="3.7 0 2" max="4 1 3">
        Шина хранения
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="0 1 2" max="1 1.3 3">
        Шина хранения
  </BoxAnnotation>

<IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Один ко многим, многие к одному (и многие ко многим)

Разумеется, необязательно ограничиваться одним устройством <ItemLink id="import_bus" />, <ItemLink id="export_bus" /> или <ItemLink id="storage_bus" />

<GameScene zoom="3" background="transparent">
<ImportStructure src="../assets/assemblies/many_to_many_pipe.snbt" />

<IsometricCamera yaw="185" pitch="30" />
</GameScene>

## Поставка в несколько мест

Из всего этого можно вывести способ отправлять ингредиенты с одной грани устройства <ItemLink id="pattern_provider" /> во множество мест — например, в ряд машин или на разные грани одной машины.

Трубы «импорт -> хранение» и «хранение -> экспорт» здесь не подходят: в устройстве <ItemLink id="pattern_provider" /> ингредиентов на самом деле никогда нет. Поставщики *выталкивают* ингредиенты в соседние инвентари, так что нужен соседний инвентарь, который умеет ещё и импортировать предметы.

Похоже на... <ItemLink id="interface" />! Убедитесь, что поставщик направленный или плоский и/или интерфейс плоский, чтобы они не образовали сетевое соединение.

<GameScene zoom="6" background="transparent">
<ImportStructure src="../assets/assemblies/provider_interface_storage.snbt" />

<BoxAnnotation color="#dddddd" min="2.7 0 1" max="3 1 2">
        Интерфейс (обязательно плоский, не полноблочный)
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 0 0" max="1.3 1 4">
        Шины хранения
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="0 0 0" max="1 1 4">
        Куда нужно поставлять шаблоны (несколько машин или несколько граней одной машины)
  </BoxAnnotation>

<IsometricCamera yaw="185" pitch="30" />
</GameScene>