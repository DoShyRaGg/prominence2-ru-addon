---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Регулятор
  icon: controller
  position: 110
categories:
- network infrastructure
item_ids:
- ae2:controller
---

# Регулятор

<BlockImage id="controller" p:state="online" scale="8" />

Регулятор — центр маршрутизации [МЭ-сети](../ae2-mechanics/me-network-connections.md). Без него сеть считается «сетью без регулятора» и может иметь не больше 8 [устройств](../ae2-mechanics/devices.md), использующих каналы.

В одной [МЭ-сети](../ae2-mechanics/me-network-connections.md) не может быть 2 регуляторов.

Регулятор даёт 32 [канала](../ae2-mechanics/channels.md) на каждую грань.

Для работы регулятору нужно 6 AE/т на каждый блок. Каждый блок регулятора хранит 8000 AE, так что большим сетям может понадобиться дополнительное хранилище энергии. Подробнее — в разделе [«Энергия»](../ae2-mechanics/energy.md).

Многоблочные регуляторы можно строить довольно свободно.

<GameScene zoom="2" background="transparent">
  <ImportStructure src="../assets/assemblies/controllers.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Однако нужно соблюдать несколько правил:

1.  Все блоки регулятора в [МЭ-сети](../ae2-mechanics/me-network-connections.md) должны быть соединены, иначе они покраснеют.
2.  Регулятор должен помещаться в 7×7×7, иначе он покраснеет.
3.  У блока регулятора может быть 2 соседних блока не более чем по одной оси; блок, нарушающий это правило, отключится и покраснеет.

<GameScene zoom="2" background="transparent">
  <ImportStructure src="../assets/assemblies/controller_rules.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Если все правила соблюдены и есть питание, регулятор светится и переливается цветами.

Нажав ПКМ по регулятору, можно открыть тот же интерфейс, что и у устройства <ItemLink id="network_tool" />

## Рецепт

<RecipeFor id="controller" />
