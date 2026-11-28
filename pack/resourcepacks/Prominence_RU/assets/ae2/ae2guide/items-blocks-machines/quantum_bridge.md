---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Квантовый мост
  icon: quantum_ring
  position: 110
categories:
- network infrastructure
item_ids:
- ae2:quantum_link
- ae2:quantum_ring
---

# Квантовый сетевой мост

![Собранный квантовый сетевой мост](../assets/diagrams/quantum_bridge_demonstration.png)

Квантовые сетевые мосты продлевают [сеть](../ae2-mechanics/me-network-connections.md) на любое расстояние и даже между измерениями. Всего они передают 32 канала (независимо от того, как кабели подключены к граням) — по сути это беспроводной [плотный кабель](cables.md#dense-cable).

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/quantum_bridge_internal_structure_1.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/quantum_bridge_internal_structure_2.snbt" />

  <BoxAnnotation color="#33dd33" min="1 1 1" max="6 2 3">
        Воображаемый кабель между двумя концами
  </BoxAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Важно: **обе стороны должны быть прогружены**, так что если они далеко друг от друга, нужен <ItemLink id="spatial_anchor" /> или другой прогрузчик чанков.

# Квантовое кольцо

<BlockImage id="quantum_ring" scale="8" />

Восемь таких блоков вокруг устройства <ItemLink id="quantum_link" /> образуют квантовый сетевой мост. Сетевые соединения принимают только 4 блока (<ItemLink id="quantum_ring" />), прилегающие к устройству <ItemLink id="quantum_link" />; 4 угловых блока к кабелям не подключаются.

## Рецепт

<RecipeFor id="quantum_ring" />

# Камера квантовой связи

<BlockImage id="quantum_link" scale="8" />

Такой блок, окружённый кольцом (<ItemLink id="quantum_ring" />), образует квантовый сетевой мост. К кабелям он не подключается и становится частью сети только после сборки всего моста.

В инвентарь этого блока помещается только одна <ItemLink id="quantum_entangled_singularity" />; доступ к нему открыт для автоматики.

## Рецепт

<RecipeFor id="quantum_link" />
