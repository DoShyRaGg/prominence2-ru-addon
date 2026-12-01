---
navigation:
  parent: ae2-mechanics/ae2-mechanics-index.md
  title: Рост истинного кварца
  icon: quartz_cluster
---

# Рост истинного кварца

## По сути, скопировано со страницы «Начало игры»

<GameScene zoom="6" background="transparent">
<ImportStructure src="../assets/assemblies/budding_certus_1.snbt" />
</GameScene>

Почки истинного кварца растут на [цветущих блоках истинного кварца](../items-blocks-machines/budding_certus.md), как аметист. Если сломать недоросшую почку, выпадет один предмет <ItemLink id="certus_quartz_dust" /> — удача на это не влияет. Если сломать полностью выросшую друзу, выпадет четыре предмета <ItemLink id="certus_quartz_crystal" />, и удача увеличивает это число.

Цветущие блоки истинного кварца бывают 4 уровней: безупречные, потресканные, надколотые и повреждённые.

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/budding_blocks.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Каждый раз, когда почка вырастает на стадию, цветущий блок может с некоторым шансом опуститься на уровень и в итоге стать обычным блоком истинного кварца. Их можно восстановить (и создать новые цветущие блоки), бросив цветущий блок (или блок истинного кварца) в воду вместе с одним или несколькими предметами <ItemLink id="charged_certus_quartz_crystal" />.

<RecipeFor id="damaged_budding_quartz" />

Безупречные цветущие блоки не разрушаются и производят истинный кварц бесконечно. Однако их нельзя скрафтить или перенести киркой, даже с «Шёлковым касанием» (зато их *можно* перенести с помощью [пространственного хранилища](../ae2-mechanics/spatial-io.md)).

Сами по себе почки истинного кварца растут очень медленно. К счастью, <ItemLink id="growth_accelerator" />, поставленный рядом с цветущим блоком, сильно ускоряет этот процесс. Постройте несколько таких в первую очередь.

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/budding_certus_2.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

Если кварца не хватает ещё и на устройство <ItemLink id="energy_acceptor" /> или <ItemLink id="vibration_chamber" />, можно сделать предмет <ItemLink id="crank" /> и прикрепить его к торцу ускорителя.

Автоматический сбор истинного кварца [описан здесь](../example-setups/simple-certus-farm.md).