---
navigation:
  parent: items-blocks-machines/items-blocks-machines-index.md
  title: Резонирующая камера
  icon: vibration_chamber
  position: 110
categories:
- network infrastructure
item_ids:
- ae2:vibration_chamber
---

# Резонирующая камера

<BlockImage id="vibration_chamber" p:active="true" scale="8" />

Основной способ снабжать сеть [энергией](../ae2-mechanics/energy.md) — <ItemLink id="energy_acceptor" />, но резонирующая камера может напрямую вырабатывать небольшое или среднее количество AE.

По умолчанию (без [улучшений](upgrade_cards.md) и с конфигом по умолчанию) она вырабатывает 40 AE/т.

Когда хранилище [энергии](../ae2-mechanics/energy.md) сети заполнено, резонирующая камера сбавляет обороты, экономя топливо, но полностью не выключается.

## Настройки

*   Через резонирующую камеру доступна глобальная настройка отображения энергии в AE или E/FE.

## Улучшения

Резонирующая камера поддерживает следующие [улучшения](upgrade_cards.md):

*   <ItemLink id="energy_card" /> — повышает эффективность камеры на 50% за карту, максимум на 150% (250% от базовой эффективности).
*   <ItemLink id="speed_card" /> — повышает скорость сжигания на 50% за карту, максимум на 150% (250% от базовой мощности).

## Конфиг

Свойства резонирующей камеры настраиваются в файле common.json в папке ae2 внутри папки config вашей директории .minecraft.

*   baseEnergyPerFuelTick — базовая эффективность камеры без улучшений.
*   minEnergyPerGameTick — минимально возможная выработка (камера всегда понемногу сжигает топливо, даже если сети энергия не нужна).
*   maxEnergyPerGameTick — максимальная выработка (и скорость) камеры без улучшений.

## Рецепт

<RecipeFor id="vibration_chamber" />
