---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Цветущий истинный кварц
  icon: flawless_budding_quartz
  position: 010
categories:
- misc ingredients blocks
item_ids:
- ae2:flawless_budding_quartz
- ae2:flawed_budding_quartz
- ae2:chipped_budding_quartz
- ae2:damaged_budding_quartz
- ae2:small_quartz_bud
- ae2:medium_quartz_bud
- ae2:large_quartz_bud
- ae2:quartz_cluster
---

# Цветущий истинный кварц

(см. также [«Рост истинного кварца»](../ae2-mechanics/certus-growth.md))

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/budding_blocks.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Почки истинного кварца растут на цветущих блоках истинного кварца, как аметист. Эти блоки встречаются в [метеоритах](../ae2-mechanics/meteorites.md). Цветущие блоки бывают 4 уровней: безупречные, потресканные, надколотые и повреждённые. Проще всего различать их с помощью модов вроде HWYLA, Jade, The One Probe и т. п. (или на экране F3).

Потресканные, надколотые и повреждённые цветущие блоки каждый раз, когда почка вырастает на стадию, могут с некоторым шансом опуститься на уровень и в итоге стать обычным блоком (<ItemLink id="quartz_block" />).

Безупречный цветущий истинный кварц не портится от роста почек и служит бесконечным источником.

Если сломать цветущий блок обычной киркой, он опустится на 1 уровень. Если киркой с «Шёлковым касанием» — не опустится, если только не был безупречным. **Значит, безупречные цветущие блоки нельзя забрать и перенести киркой**. Вместо этого их можно вырезать и вставлять с помощью [пространственного хранилища](../ae2-mechanics/spatial-io.md).

## Рецепты

Потресканные, надколотые и повреждённые цветущие блоки можно получить, бросив в воду цветущий блок предыдущего уровня (или <ItemLink id="quartz_block" />) вместе с одним или несколькими предметами <ItemLink id="charged_certus_quartz_crystal" />.

Безупречный цветущий истинный кварц скрафтить нельзя — его можно только найти в мире.

<Row>
  <RecipeFor id="damaged_budding_quartz" />

  <RecipeFor id="chipped_budding_quartz" />

  <RecipeFor id="flawed_budding_quartz" />
</Row>
