---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Интерфейс
  icon: interface
  position: 210
categories:
- devices
item_ids:
- ae2:interface
- ae2:cable_interface
---

# Интерфейс

<Row gap="20">
<BlockImage id="interface" scale="8" />
<GameScene zoom="8" background="transparent">
  <ImportStructure src="../assets/blocks/cable_interface.snbt" />
</GameScene>
</Row>

Интерфейс работает как маленький сундук и бак для жидкостей, который сам пополняется из [сетевого хранилища](../ae2-mechanics/import-export-storage.md) или сбрасывает в него содержимое — в зависимости от того, что задано держать в его слотах. Он старается сделать это за один игровой такт и может пополнить или опустошить до 9 стаков за такт, так что это быстрый способ импорта и экспорта, если у вас быстрые предметные трубы.

Ещё одно полезное свойство: большинство баков хранит только 1 вид жидкости, а интерфейс — до 9, да ещё и предметы. По сути это сундук/многожидкостный бак с дополнительными функциями, и эти функции можно отключить, просто не подключая его ни к какой сети. Поэтому интерфейсы пригодятся в редких случаях, когда нужно хранить понемногу много разного.

## Как интерфейс устроен внутри

Как уже говорилось, интерфейс — это по сути сундук/бак с прикреплёнными супер-пупер шинами импорта (<ItemLink id="import_bus" />) и экспорта (<ItemLink id="export_bus" />) и кучей излучателей уровня (<ItemLink id="level_emitter" />).

<GameScene zoom="3" interactive={true}>
  <ImportStructure src="../assets/assemblies/interface_internals.snbt" />

  <BoxAnnotation color="#dddddd" min="1.3 0.3 1.3" max="9.7 1 1.7">
        Куча излучателей уровня, управляющих заданным запасом
        <GameScene zoom="4" background="transparent">
        <ImportStructure src="../assets/blocks/level_emitter.snbt" />
        </GameScene>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1.3 4 1.3" max="9.7 4.7 1.7">
        Куча излучателей уровня, управляющих заданным запасом
        <GameScene zoom="4" background="transparent">
        <ImportStructure src="../assets/blocks/level_emitter.snbt" />
        </GameScene>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1.3 1.3 1.3" max="9.7 2 1.7">
        Куча супер-пупер шин импорта, переносящих по 1 стаку за игровой такт
        <GameScene zoom="4" background="transparent">
        <ImportStructure src="../assets/blocks/import_bus.snbt" />
        </GameScene>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1.3 3 1.3" max="9.7 3.7 1.7">
        Куча супер-пупер шин экспорта, переносящих по 1 стаку за игровой такт
        <GameScene zoom="4" background="transparent">
        <ImportStructure src="../assets/blocks/export_bus.snbt" />
        </GameScene>
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1 2 1" max="10 3 2">
        9 отдельных внутренних слотов
  </BoxAnnotation>

  <IsometricCamera yaw="195" pitch="15" />
</GameScene>

## Особые взаимодействия

У интерфейсов есть и несколько особых взаимодействий с другими [устройствами](../ae2-mechanics/devices.md) AE2:

<ItemLink id="storage_bus" /> на ненастроенном интерфейсе показывает своей сети всё [сетевое хранилище](../ae2-mechanics/import-export-storage.md) сети интерфейса — будто сеть интерфейса это один большой сундук, на котором стоит шина хранения. Если задать в слотах фильтра интерфейса какой-нибудь предмет для запаса, это поведение отключается.

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/interface_storage.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Поставщики шаблонов особым образом взаимодействуют с интерфейсами в [подсетях](../ae2-mechanics/subnetworks.md): если интерфейс не настроен, поставщик полностью пропускает его и выталкивает прямо в [хранилище](../ae2-mechanics/import-export-storage.md) подсети, не заполняя интерфейс партиями рецепта и, что важнее, не отправляя следующую партию, пока в хранилище не появится место.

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

## Варианты

Интерфейсы бывают 2 видов: обычные и плоские ([часть кабеля](../ae2-mechanics/cable-subparts.md)). От этого зависит, с каких сторон доступен их инвентарь и на какие стороны они передают подключение к сети.

*   Обычные интерфейсы позволяют загружать, забирать и обращаться к инвентарю со всех сторон и, как большинство машин AE2, работают как кабель, передавая подключение к сети на все стороны.

*   Плоские интерфейсы — это [части кабеля](../ae2-mechanics/cable-subparts.md), поэтому на один кабель можно поставить несколько штук, что позволяет делать компактные установки. Загружать, забирать и обращаться к их инвентарю можно с лицевой стороны, но подключение к сети с лицевой стороны они не передают.

Обычный и плоский интерфейсы можно превращать друг в друга в сетке крафта.

## Настройки

Верхние слоты интерфейса задают, что он должен держать в себе. Если положить туда предмет или перетащить его из JEI/REI, появится гаечный ключ для настройки количества.

Нажмите ПКМ ёмкостью с жидкостью (ведром или баком), чтобы поставить в фильтр саму жидкость, а не ведро или бак.

## Улучшения

Интерфейс поддерживает следующие [улучшения](upgrade_cards.md):

*   <ItemLink id="fuzzy_card" /> — позволяет фильтровать по степени износа и/или игнорировать NBT предметов
*   <ItemLink id="crafting_card" /> — позволяет интерфейсу отправлять запросы в систему [автокрафта](../ae2-mechanics/autocrafting.md), чтобы получить нужные предметы. Сначала он попробует взять предметы из хранилища и только потом закажет изготовление новых.

## Приоритет

Приоритет задаётся нажатием на гаечный ключ в правом верхнем углу интерфейса. Интерфейсы с более высоким приоритетом получают предметы раньше интерфейсов с более низким,

## Рецепты

<Recipe id="network/blocks/interfaces_interface" />

<RecipeFor id="cable_interface" />
