---
navigation:
  parent: example-setups/example-setups-index.md
  title: Автоматизация зарядника
  icon: charger
---

# Автоматизация зарядника

Учтите: здесь используется <ItemLink id="pattern_provider" />, так что схема рассчитана на встраивание в вашу систему [автокрафта](../ae2-mechanics/autocrafting.md). Если нужно просто автоматизировать отдельный <ItemLink id="charger" />, используйте воронки, сундуки и тому подобное.

Автоматизировать <ItemLink id="charger" /> довольно просто. <ItemLink id="pattern_provider" /> заталкивает ингредиент в зарядник, а затем [подсеть-«труба»](pipe-subnet.md) или другая предметная труба возвращает результат в поставщик.

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/charger_automation.snbt" />

<BoxAnnotation color="#dddddd" min="1 0 0" max="2 1 1">
        (1) Поставщик шаблонов: в настройках по умолчанию, с нужными шаблонами обработки. Также питает зарядник энергией.

        ![Шаблон для зарядника](../assets/diagrams/charger_pattern_small.png)
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="0 1 0" max="1 1.3 1">
        (2) Шина импорта: в настройках по умолчанию.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 1 0" max="2 1.3 1">
        (3) Шина хранения: в настройках по умолчанию.
  </BoxAnnotation>

<DiamondAnnotation pos="4 0.5 0.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

* <ItemLink id="pattern_provider" /> (1) — в настройках по умолчанию, с нужными шаблонами (<ItemLink id="processing_pattern" />). Кроме того, он питает [энергией](../ae2-mechanics/energy.md) устройство <ItemLink id="charger" />, поскольку работает как [кабель](../items-blocks-machines/cables.md).
  
    ![Шаблон для зарядника](../assets/diagrams/charger_pattern.png)

* <ItemLink id="import_bus" /> (2) — в настройках по умолчанию.
* <ItemLink id="storage_bus" /> (3) — в настройках по умолчанию.

## Как это работает

1. <ItemLink id="pattern_provider" /> заталкивает ингредиенты в устройство <ItemLink id="charger" />.
2. Зарядник делает своё зарядное дело.
3. <ItemLink id="import_bus" /> в зелёной подсети достаёт результат из зарядника и пытается положить его в [сетевое хранилище](../ae2-mechanics/import-export-storage.md).
4. Единственное хранилище в зелёной подсети — <ItemLink id="storage_bus" />, которая кладёт готовые предметы в поставщик шаблонов, возвращая их в основную сеть.
