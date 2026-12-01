---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Кабели
  icon: fluix_glass_cable
  position: 110
categories:
- network infrastructure
item_ids:
- ae2:white_glass_cable
- ae2:orange_glass_cable
- ae2:magenta_glass_cable
- ae2:light_blue_glass_cable
- ae2:yellow_glass_cable
- ae2:lime_glass_cable
- ae2:pink_glass_cable
- ae2:gray_glass_cable
- ae2:light_gray_glass_cable
- ae2:cyan_glass_cable
- ae2:purple_glass_cable
- ae2:blue_glass_cable
- ae2:brown_glass_cable
- ae2:green_glass_cable
- ae2:red_glass_cable
- ae2:black_glass_cable
- ae2:fluix_glass_cable
- ae2:white_covered_cable
- ae2:orange_covered_cable
- ae2:magenta_covered_cable
- ae2:light_blue_covered_cable
- ae2:yellow_covered_cable
- ae2:lime_covered_cable
- ae2:pink_covered_cable
- ae2:gray_covered_cable
- ae2:light_gray_covered_cable
- ae2:cyan_covered_cable
- ae2:purple_covered_cable
- ae2:blue_covered_cable
- ae2:brown_covered_cable
- ae2:green_covered_cable
- ae2:red_covered_cable
- ae2:black_covered_cable
- ae2:fluix_covered_cable
- ae2:white_covered_dense_cable
- ae2:orange_covered_dense_cable
- ae2:magenta_covered_dense_cable
- ae2:light_blue_covered_dense_cable
- ae2:yellow_covered_dense_cable
- ae2:lime_covered_dense_cable
- ae2:pink_covered_dense_cable
- ae2:gray_covered_dense_cable
- ae2:light_gray_covered_dense_cable
- ae2:cyan_covered_dense_cable
- ae2:purple_covered_dense_cable
- ae2:blue_covered_dense_cable
- ae2:brown_covered_dense_cable
- ae2:green_covered_dense_cable
- ae2:red_covered_dense_cable
- ae2:black_covered_dense_cable
- ae2:fluix_covered_dense_cable
- ae2:white_smart_cable
- ae2:orange_smart_cable
- ae2:magenta_smart_cable
- ae2:light_blue_smart_cable
- ae2:yellow_smart_cable
- ae2:lime_smart_cable
- ae2:pink_smart_cable
- ae2:gray_smart_cable
- ae2:light_gray_smart_cable
- ae2:cyan_smart_cable
- ae2:purple_smart_cable
- ae2:blue_smart_cable
- ae2:brown_smart_cable
- ae2:green_smart_cable
- ae2:red_smart_cable
- ae2:black_smart_cable
- ae2:fluix_smart_cable
- ae2:white_smart_dense_cable
- ae2:orange_smart_dense_cable
- ae2:magenta_smart_dense_cable
- ae2:light_blue_smart_dense_cable
- ae2:yellow_smart_dense_cable
- ae2:lime_smart_dense_cable
- ae2:pink_smart_dense_cable
- ae2:gray_smart_dense_cable
- ae2:light_gray_smart_dense_cable
- ae2:cyan_smart_dense_cable
- ae2:purple_smart_dense_cable
- ae2:blue_smart_dense_cable
- ae2:brown_smart_dense_cable
- ae2:green_smart_dense_cable
- ae2:red_smart_dense_cable
- ae2:black_smart_dense_cable
- ae2:fluix_smart_dense_cable
---

# Кабели

<GameScene zoom="3" background="transparent">
  <ImportStructure src="../assets/assemblies/cables.snbt" />
  <IsometricCamera yaw="180" pitch="30" />
</GameScene>

МЭ-сеть образуют и соседние машины с поддержкой МЭ, но основной способ протянуть МЭ-сеть на большое расстояние — кабели.

Кабели разных цветов не соединяются с соседними, что позволяет эффективнее распределять [каналы](../ae2-mechanics/channels.md). Цвет кабеля также влияет на цвет подключённых терминалов, так что не обязательно делать все терминалы фиолетовыми. Флюисовые кабели соединяются с кабелями любого цвета.

Важно: **КАНАЛЫ НИКАК НЕ СВЯЗАНЫ С ЦВЕТОМ КАБЕЛЯ**

## Важное замечание

**Если вы новичок в AE2 и плохо знакомы с каналами, везде, где можно, используйте умный и плотный умный кабель. Они показывают, как каналы проходят по сети, и делают их поведение понятнее.**

## Ещё одно замечание

**Это не трубы для предметов, жидкостей, энергии и т. п.** У них нет внутреннего инвентаря, поставщики шаблонов и машины ничего в них не «выталкивают» — они лишь объединяют [устройства](../ae2-mechanics/devices.md) AE2 в сеть.

## Стеклянный кабель

<GameScene zoom="6" background="transparent">
<ImportStructure src="../assets/assemblies/fluix_glass_cable.snbt" />
<IsometricCamera yaw="195" pitch="30" />
</GameScene>

<ItemLink id="fluix_glass_cable" /> — самый простой в изготовлении кабель: передаёт энергию и до 8 [каналов](../ae2-mechanics/channels.md). Бывает 17 цветов (по умолчанию — флюисовый) и красится любым из 16 красителей.

Чтобы скрафтить цветной кабель, окружите краситель 8 кабелями одного типа (цвет кабелей неважен, но тип — стеклянный, умный и т. д. — должен совпадать). Кабели можно красить и прямо в мире любой совместимой кистью.

Чтобы снять краску, скрафтите цветной кабель с ведром воды.

Обернув кабель шерстью, получите <ItemLink id="fluix_covered_cable" />, а скрафтив <ItemLink id="fluix_smart_cable" />, лучше поймёте, что происходит с вашими [каналами](../ae2-mechanics/channels.md).

<RecipeFor id="fluix_glass_cable" />

<RecipeFor id="blue_glass_cable" />

## Покрытый кабель

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/fluix_covered_cable.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Покрытый кабель не даёт никаких игровых преимуществ перед обычным (<ItemLink id="fluix_glass_cable" />). Его можно использовать просто как другой внешний вид, если он вам больше нравится.

Красится так же, как <ItemLink id="fluix_glass_cable" />. Из четырёх кабелей (<ItemLink id="fluix_covered_cable" />) с редстоуном и светокамнем крафтится <ItemLink id="fluix_covered_dense_cable" />.

<Recipe id="network/cables/covered_fluix" />

<RecipeFor id="blue_covered_cable" />

## Плотный кабель

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/fluix_covered_dense_cable.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Кабель повышенной ёмкости: пропускает 32 канала, а не 8, как обычный. Однако шины на него ставить нельзя, так что перед шинами и панелями нужно перейти с плотного кабеля на более тонкий (например, <ItemLink id="fluix_glass_cable" /> или <ItemLink id="fluix_smart_cable" />).

Плотные кабели немного меняют правило «кратчайшего пути»: каналы идут кратчайшим путём к плотному кабелю, а затем кратчайшим путём по нему к регулятору.

<Recipe id="network/cables/dense_covered_fluix" />

<RecipeFor id="blue_covered_dense_cable" />

## Умный кабель

<Row>
<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/fluix_smart_cable.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>
<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/fluix_smart_dense_cable.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>
</Row>

Внешне он немного похож на <ItemLink id="fluix_covered_cable" />, но выполняет диагностическую функцию — показывает загрузку каналов: каналы видны как светящиеся цветные линии вдоль чёрной полосы на кабеле, так что сразу понятно, как используются каналы в сети. В обычном умном кабеле первые четыре канала отображаются линиями цвета кабеля, следующие четыре — белыми. В плотном умном кабеле каждая полоса означает 4 канала.

В сетях с регулятором (<ItemLink id="controller" />) линии на кабелях показывают точный путь каналов.

В сетях без регулятора умные кабели показывают число каналов, занятых во всей сети, а не число каналов, проходящих по конкретному кабелю.

Красятся так же, как <ItemLink id="fluix_glass_cable" />.

<Recipe id="network/cables/smart_fluix" />

<Recipe id="network/cables/dense_smart_fluix" />

<RecipeFor id="blue_smart_cable" />
