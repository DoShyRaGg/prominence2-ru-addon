---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Мультиблок ЦП изготовления (хранилище, сопроцессор, монитор, блок)
  icon: 1k_crafting_storage
  position: 210
categories:
- devices
item_ids:
- ae2:1k_crafting_storage
- ae2:4k_crafting_storage
- ae2:16k_crafting_storage
- ae2:64k_crafting_storage
- ae2:256k_crafting_storage
- ae2:crafting_accelerator
- ae2:crafting_monitor
- ae2:crafting_unit
---

# ЦП изготовления

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/crafting_cpus.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

<Row>
  <BlockImage id="1k_crafting_storage" scale="4" />

  <BlockImage id="crafting_accelerator" scale="4" />

  <BlockImage id="crafting_monitor" scale="4" />

  <BlockImage id="crafting_unit" scale="4" />
</Row>

ЦП изготовления управляют запросами и заданиями изготовления. Они хранят промежуточные ингредиенты, пока выполняются многошаговые задания, и определяют, насколько большими могут быть задания и отчасти — как быстро они выполняются. Подробнее — в разделе [«Автокрафт»](../ae2-mechanics/autocrafting.md).

Каждый ЦП изготовления выполняет 1 запрос или задание, так что если вы хотите одновременно заказать вычислительный процессор и 256 гладкого камня, нужно 2 мультиблока ЦП.

Их можно настроить на выполнение запросов от игроков, от автоматики (шин экспорта и интерфейсов) или от обоих.

ПКМ по любому его блоку открывает экран статуса изготовления, где видно, как продвигается текущее задание ЦП.

## Настройки

*   ЦП можно настроить принимать запросы только от игроков, только от автоматики (например, от устройств <ItemLink id="export_bus" /> с картой <ItemLink id="crafting_card" />) или от обоих.

## Постройка

ЦП изготовления — мультиблоки; они должны быть сплошными прямоугольными параллелепипедами без пустот. Они собираются из нескольких компонентов.

В каждом ЦП должен быть хотя бы 1 блок хранилища для изготовления (самый маленький рабочий ЦП — это и есть одно хранилище для изготовления на 1k).

# Блок создания

<BlockImage id="crafting_unit" scale="4" />

(Необязательно) Блоки создания просто заполняют пространство в ЦП, чтобы он был сплошным параллелепипедом, если других компонентов не хватает. Кроме того, это базовый ингредиент остальных компонентов.

<RecipeFor id="crafting_unit" />

# Хранилище для изготовления

<Row>
  <BlockImage id="1k_crafting_storage" scale="4" />

  <BlockImage id="4k_crafting_storage" scale="4" />

  <BlockImage id="16k_crafting_storage" scale="4" />

  <BlockImage id="64k_crafting_storage" scale="4" />

  <BlockImage id="256k_crafting_storage" scale="4" />
</Row>

(Обязательно) Хранилища для изготовления бывают всех стандартных размеров ячеек (1k, 4k, 16k, 64k, 256k). Они хранят ингредиенты и промежуточные ингредиенты изготовления, поэтому, чтобы ЦП справлялся с заданиями с большим количеством ингредиентов, нужно больше хранилищ или более крупные.

<Column>
  <Row>
    <RecipeFor id="1k_crafting_storage" />

    <RecipeFor id="4k_crafting_storage" />

    <RecipeFor id="16k_crafting_storage" />
  </Row>

  <Row>
    <RecipeFor id="64k_crafting_storage" />

    <RecipeFor id="256k_crafting_storage" />
  </Row>
</Column>

# Блок совместной обработки изготовления

<BlockImage id="crafting_accelerator" scale="4" />

(Необязательно) Сопроцессоры заставляют систему чаще рассылать партии ингредиентов из устройств <ItemLink id="pattern_provider" />. Так поставщики успевают за быстро работающими машинами. Например, поставщик шаблонов, окружённый сборщиками (<ItemLink id="molecular_assembler" />), может выталкивать ингредиенты быстрее, чем их обработает один сборщик, распределяя партии между всеми соседними сборщиками.

<RecipeFor id="crafting_accelerator" />

# Монитор изготовления

<BlockImage id="crafting_monitor" scale="4" />

(Необязательно) Монитор изготовления показывает задание, которое ЦП выполняет в данный момент. Экран можно покрасить, используя <ItemLink id="color_applicator" />.

<RecipeFor id="crafting_monitor" />
