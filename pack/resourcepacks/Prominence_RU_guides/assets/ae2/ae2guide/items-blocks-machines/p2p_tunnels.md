---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: P2P-туннели
  icon: me_p2p_tunnel
  position: 210
categories:
- devices
item_ids:
- ae2:me_p2p_tunnel
- ae2:redstone_p2p_tunnel
- ae2:item_p2p_tunnel
- ae2:fluid_p2p_tunnel
- ae2:fe_p2p_tunnel
- ae2:light_p2p_tunnel
---

# P2P-туннели

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/p2p_tunnels.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

P2P-туннели позволяют перемещать по сети предметы, жидкости, сигналы редстоуна, энергию, свет и [каналы](../ae2-mechanics/channels.md), не взаимодействуя с самой сетью напрямую. Видов P2P-туннелей много, но каждый переносит только свой тип вещей. По сути это порталы, напрямую соединяющие две грани блоков на расстоянии. Они не двусторонние: у них есть определённые входы и выходы.

![Портал](../assets/assemblies/p2p_portal.png)

Например, воронка, направленная на предметный P2P-туннель, ведёт себя так, будто подключена прямо к бочке, и предметы потекут.

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/p2p_hopper_barrel.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Но две стоящие рядом бочки друг другу предметы передавать не будут.

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/p2p_barrel_barrel.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Есть и другие виды, например редстоуновый P2P-туннель.

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/p2p_redstone.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Виды P2P-туннелей и их настройка

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/p2p_tunnels.snbt" />
  <IsometricCamera yaw="180" pitch="90" />
</GameScene>

P2P-туннели бывают многих видов. Напрямую крафтится только МЭ P2P-туннель; остальные получаются, если нажать ПКМ определёнными предметами по другому P2P-туннелю:
- МЭ P2P-туннель — ПКМ любым [кабелем](../items-blocks-machines/cables.md).
- Редстоуновый P2P-туннель — ПКМ разными компонентами редстоуна.
- Предметный P2P-туннель — ПКМ сундуком или воронкой.
- Жидкостный P2P-туннель — ПКМ ведром или бутылкой.
- Энергетический P2P-туннель — ПКМ почти любым предметом, хранящим энергию.
- Светлый P2P-туннель — ПКМ факелом или светокамнем

У некоторых видов туннелей есть особенности. Например, каналы МЭ P2P-туннелей не проходят через другие МЭ P2P-туннели, а энергетические P2P-туннели косвенно берут «налог» в 5% с проходящей через них FE или E, увеличивая собственное потребление [энергии](../ae2-mechanics/energy.md).

## Самое частое применение P2P

Чаще всего МЭ P2P-туннель используют, чтобы уплотнить передачу [каналов](../ae2-mechanics/channels.md): вместо пучка плотных кабелей много каналов можно провести по одному плотному кабелю.

В этом примере 8 входов МЭ P2P берут 256 каналов (8×32) у устройства <ItemLink id="controller" /> основной сети, а 8 выходов МЭ P2P выдают их в другом месте. Обратите внимание: каждый вход или выход P2P-туннеля занимает 1 канал. Так много каналов можно провести по тонкому кабелю. А поскольку наши P2P-туннели стоят в отдельной [подсети](../ae2-mechanics/subnetworks.md), каналы основной сети на это даже не тратятся! Заметьте также: P2P-туннели можно ставить прямо на регулятор, но если поставить между ними [плотный умный кабель](../items-blocks-machines/cables.md#smart-cable), каналы будет легче увидеть.

<GameScene zoom="4" interactive={true}>
  <ImportStructure src="../assets/assemblies/p2p_compact_channels.snbt" />

  <BoxAnnotation color="#dddddd" min="1.3 1.3 6.3" max="2 2.7 6.7">
        Кварцевое волокно передаёт энергию между основной сетью и подсетью P2P.
  </BoxAnnotation>

  <IsometricCamera yaw="225" pitch="30" />
</GameScene>

Ещё один пример (в том числе с [квантовыми мостами](quantum_bridge.md)) — на этой схеме из Paint, которую мне лень приводить в порядок:

![P2P и квантовые мосты](../assets/diagrams/p2p_quantum_network.png)

## Вложенность

Однако так нельзя провести бесконечное число каналов по одному кабелю. Канал МЭ P2P-туннеля не проходит через другой МЭ P2P-туннель, поэтому вкладывать их друг в друга нельзя. Обратите внимание: внешний слой МЭ P2P-туннелей на красных кабелях отключён. Это касается только МЭ P2P-туннелей — туннели других видов через МЭ P2P-туннель проходят, как видно по нормально работающим редстоуновым P2P-туннелям.

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/p2p_nesting.snbt" />
  <IsometricCamera yaw="225" pitch="30" />
</GameScene>

## Связывание

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/p2p_linking_frequency.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Концы P2P-туннеля связываются с помощью предмета <ItemLink id="memory_card" />. Частота отображается на задней стороне туннеля как квадрат 2×2 из цветов.
- Shift+ПКМ — создать новую частоту связи P2P.
- ПКМ — вставить настройки, карты улучшений или частоту связи.

Туннель, по которому нажали Shift+ПКМ, станет входом, а тот, по которому нажали ПКМ, — выходом. Выходов может быть несколько, но у МЭ P2P-туннелей каналы, входящие во вход, делятся между выходами, так что размножить каналы не получится.

## Рецепт

<RecipeFor id="me_p2p_tunnel" />