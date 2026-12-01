---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Молекулярный сборщик
  icon: molecular_assembler
  position: 310
categories:
- machines
item_ids:
- ae2:molecular_assembler
---

# Молекулярный сборщик

<BlockImage id="molecular_assembler" scale="8" />

Молекулярный сборщик принимает вставленные в него предметы и выполняет операцию, заданную соседним устройством <ItemLink id="pattern_provider" /> или вставленным шаблоном (<ItemLink id="crafting_pattern" />, <ItemLink id="smithing_table_pattern" /> или <ItemLink id="stonecutting_pattern" />), после чего выталкивает результат в соседние инвентари.

В этом сборщике шаблон изготовления с рецептом «1 дубовое бревно = 4 дубовые доски». Когда в верхнюю воронку подаются дубовые брёвна, сборщик крафтит доски и выплёвывает их в нижнюю воронку.

<GameScene zoom="6" background="transparent">
  <ImportStructure src="../assets/assemblies/standalone_assembler.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Основное применение молекулярного сборщика

Однако основное применение сборщиков — рядом с устройством <ItemLink id="pattern_provider" />. В этом случае поставщики шаблонов ведут себя особым образом: вместе с ингредиентами они передают соседним сборщикам сведения о нужном шаблоне. Поскольку сборщики сами выталкивают результат в соседние инвентари (а значит, и в слоты возврата поставщика шаблонов), для автоматизации шаблонов изготовления достаточно поставить сборщик на поставщик шаблонов.

<GameScene zoom="4" background="transparent">
  <ImportStructure src="../assets/assemblies/assembler_tower.snbt" />
  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Улучшения

Молекулярный сборщик поддерживает следующие [улучшения](upgrade_cards.md):

*   <ItemLink id="speed_card" />

## Рецепт

<RecipeFor id="molecular_assembler" />

## Примечание

Optifine ломает функцию «выталкивать в соседние инвентари», так что большинство схем со сборщиками работать не будет.