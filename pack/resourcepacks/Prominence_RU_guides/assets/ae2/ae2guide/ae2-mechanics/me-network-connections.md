---
navigation:
  parent: ae2-mechanics/ae2-mechanics-index.md
  title: Сетевые соединения
  icon: fluix_glass_cable
---

# Сетевые соединения

## Что значит «сеть»?

«Сеть» — группа [устройств](../ae2-mechanics/devices.md), связанных блоками, способными передавать [каналы](../ae2-mechanics/channels.md): [кабелями](../items-blocks-machines/cables.md) или полноблочными машинами и [устройствами](../ae2-mechanics/devices.md) (<ItemLink id="charger" />, <ItemLink id="interface" />, <ItemLink id="drive" /> и т. д.). Строго говоря, даже один кабель — уже сеть.

## Отступление о расположении устройств

Для [устройств](../ae2-mechanics/devices.md) с какой-то сетевой функцией (например, <ItemLink id="interface" /> помещает в [сетевое хранилище](../ae2-mechanics/import-export-storage.md) и забирает из него, <ItemLink id="level_emitter" /> показывает содержимое сетевого хранилища, <ItemLink id="drive" /> сам является сетевым хранилищем и т. д.) физическое расположение устройства не имеет значения.

Ещё раз: **физическое расположение устройства не имеет значения**. Важно лишь, что устройство подключено к сети (и, конечно, к какой именно).

## Сетевые соединения

Проще всего узнать, что подключено к сети, с помощью устройства <ItemLink id="network_tool" />. Оно показывает все компоненты сети, так что если вы видите лишнее или не видите нужного — что-то не так.

Например, здесь 2 отдельные сети.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/2_networks_1.snbt" />

  <BoxAnnotation color="#915dcd" min="0 0 0" max="1 2 2">
        Сеть 1
  </BoxAnnotation>

<BoxAnnotation color="#915dcd" min="2 0 0" max="3 2 2">
        Сеть 2
  </BoxAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Здесь тоже 2 отдельные сети: <ItemLink id="quartz_fiber" /> передаёт [энергию](../ae2-mechanics/energy.md), но не сетевое соединение.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/2_networks_2.snbt" />

  <BoxAnnotation color="#915dcd" min="0 0 0" max="1 2 2">
        Сеть 1
  </BoxAnnotation>

  <BoxAnnotation color="#915dcd" min="1.3 0 0" max="3 2 2">
        Сеть 2
  </BoxAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

А вот здесь одна сеть, а не две. [Квантовый мост](../items-blocks-machines/quantum_bridge.md) работает как беспроводной [плотный кабель](../items-blocks-machines/cables.md#dense-cable), так что оба конца находятся в одной сети.

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/actually_1_network.snbt" />

  <BoxAnnotation color="#915dcd" min="0 0 0" max="7 3 3">
        Всё — одна сеть
  </BoxAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Здесь тоже одна сеть: цвет [кабеля](../items-blocks-machines/cables.md) никак не влияет на сетевые соединения, кроме того что кабели разных цветов не соединяются друг с другом. Все цвета соединяются с флюисовыми («неокрашенными») кабелями.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/actually_1_network_2.snbt" />

  <BoxAnnotation color="#915dcd" min="0 0 0" max="4 2 2">
        Всё — одна сеть
  </BoxAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Менее очевидные соединения

Здесь всего одна сеть: <ItemLink id="pattern_provider" />, будучи полноблочным устройством, работает как кабель, и <ItemLink id="inscriber" /> — тоже. Поэтому сетевое соединение проходит сквозь поставщик и вырезатель.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/pattern_provider_network_connection_1.snbt" />

  <BoxAnnotation color="#915dcd" min="0 0 0" max="4 2 2">
        Всё — одна сеть
  </BoxAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Чтобы этого избежать (полезно во многих схемах автокрафта с [подсетями](../ae2-mechanics/subnetworks.md)), нажмите по поставщику ПКМ, держа <ItemLink id="certus_quartz_wrench" />, чтобы сделать его направленным, — тогда он не будет пропускать каналы через одну сторону.

<Row gap="40">
<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/pattern_provider_network_connection_2.snbt" />

  <BoxAnnotation color="#915dcd" min="0 0 0" max="2 2 2">
        Сеть 1
  </BoxAnnotation>

  <BoxAnnotation color="#915dcd" min="2 0 0" max="4 2 2">
        Сеть 2
  </BoxAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/pattern_provider_directional_connection.snbt" />

  <BoxAnnotation color="#ee3333" min="1 .3 .3" max="1.3 .7 .7">
        Обратите внимание: кабель не соединяется
  </BoxAnnotation>

  <IsometricCamera yaw="255" pitch="30" />
</GameScene>
</Row>

Направленных сетевых соединений не дают и большинство [устройств](../ae2-mechanics/devices.md)-[деталей](../ae2-mechanics/cable-subparts.md) — например, <ItemLink id="import_bus" />, <ItemLink id="storage_bus" /> и <ItemLink id="cable_interface" />.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/subpart_no_connection.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>