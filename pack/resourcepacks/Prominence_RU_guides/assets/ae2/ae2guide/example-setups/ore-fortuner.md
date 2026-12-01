---
navigation:
  parent: example-setups/example-setups-index.md
  title: Автоматическая добыча руды с «Удачей»
  icon: minecraft:raw_iron
---

# Автоматизация добычи руды с «Удачей»

<ItemLink id="annihilation_plane" /> можно зачаровать любыми чарами кирки, включая «Удачу», так что очевидное применение — зачаровать несколько плоскостей на «Удачу» и заставить устройства <ItemLink id="formation_plane" /> и <ItemLink id="annihilation_plane" /> быстро ставить и ломать руду.

Учтите: шины импорта (<ItemLink id="import_bus" />) «разгоняются», так что установка начинает работать медленно и выходит на полную скорость через несколько секунд.

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/ore_fortuner.snbt" />

  <BoxAnnotation color="#dddddd" min="2.7 0 2" max="3 1 3">
        (1) Шина импорта: в ней несколько карт ускорения.
        <ItemImage id="speed_card" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="0 0 2" max="2 1 2.3">
        (2) Плоскости формирования: в настройках по умолчанию.
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="0 0 0.7" max="2 1 1">
        (3) Плоскости уничтожения: настроек нет, зачарованы на «Удачу».
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2.7 0 0" max="3 1 1">
        (4) Шина хранения: в настройках по умолчанию.
  </BoxAnnotation>

<DiamondAnnotation pos="3.5 0.5 2.5" color="#00ff00">
        Вход
    </DiamondAnnotation>

<DiamondAnnotation pos="3.5 0.5 0.5" color="#00ff00">
        Выход
    </DiamondAnnotation>

<DiamondAnnotation pos="4 0.5 1.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

*   В устройстве <ItemLink id="import_bus" /> (1) несколько карт (<ItemLink id="speed_card" />). Чем больше плоскостей формирования в массиве, тем больше карт нужно: они заставляют шину импорта забирать больше предметов за раз.
*   Плоскости (<ItemLink id="formation_plane" />, 2) — в настройках по умолчанию.
*   Плоскости (<ItemLink id="annihilation_plane" />, 3) не имеют настроек, но зачарованы на «Удачу».
*   <ItemLink id="storage_bus" /> (4) — в настройках по умолчанию.

## Как это работает

1.  <ItemLink id="import_bus" /> в зелёной подсети импортирует блоки из первой бочки в [сетевое хранилище](../ae2-mechanics/import-export-storage.md)
2.  Единственное хранилище в зелёной подсети — <ItemLink id="formation_plane" />, которая ставит блоки.
3.  <ItemLink id="annihilation_plane" /> в оранжевой подсети ломает блоки с «Удачей».
4.  <ItemLink id="storage_bus" /> в оранжевой подсети складывает добытое во вторую бочку.
