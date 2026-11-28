---
navigation:
  parent: example-setups/example-setups-index.md
  title: Простая ферма истинного кварца
  icon: certus_quartz_crystal
  position: 110
---

# Простая ферма истинного кварца

Как сказано в разделе [«Рост истинного кварца»](../ae2-mechanics/certus-growth.md), для автоматического сбора <ItemLink id="certus_quartz_crystal" /> нужны устройства <ItemLink id="annihilation_plane" /> и <ItemLink id="storage_bus" />. <ItemLink id="growth_accelerator" /> сильно ускоряет рост почек истинного кварца, а плоскости ломают полностью выросшую друзу (<ItemLink id="quartz_cluster" />). Фильтровать их можно благодаря подозрительно удачной особенности: недозревшие почки истинного кварца дают <ItemLink id="certus_quartz_dust" />, а не ничего.

С блоком <ItemLink id="flawless_budding_quartz" /> эта ферма работает полностью автоматически, но потресканные, надколотые и повреждённые цветущие блоки придётся менять вручную. Или автоматически — как описано в разделах [«Полуавтоматическая ферма истинного кварца»](semiauto-certus-farm.md) и [«Продвинутая ферма истинного кварца»](advanced-certus-farm.md).

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/simple_certus_farm.snbt" />

  <BoxAnnotation color="#dddddd" min="3.7 1 1" max="4 2 2">
        (1) Плоскость уничтожения: настроек нет, но её можно зачаровать на «Удачу».
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="3 1 1" max="3.3 2 2">
        (2) Шина хранения №1: фильтр — кристалл истинного кварца.
        <ItemImage id="certus_quartz_crystal" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="3 1 .7" max="2 2 1">
        (3) Шина хранения №2: фильтр — кристалл истинного кварца. Приоритет выше, чем у основного хранилища.
        <ItemImage id="certus_quartz_crystal" scale="2" />
  </BoxAnnotation>

<DiamondAnnotation pos="1 0.5 0.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

* Первая <ItemLink id="annihilation_plane" /> (1) не имеет настроек, но её можно зачаровать на «Удачу».
* Первая <ItemLink id="storage_bus" /> (2) с фильтром: <ItemLink id="certus_quartz_crystal" />.
* Вторая <ItemLink id="storage_bus" /> (3) с фильтром: <ItemLink id="certus_quartz_crystal" />; её [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority) выше, чем у основного хранилища.

## Как это работает

1. <ItemLink id="annihilation_plane" /> пытается сломать то, что перед ней, но может сломать только <ItemLink id="quartz_cluster" />: единственное хранилище в подсети — <ItemLink id="storage_bus" /> с фильтром «<ItemLink id="certus_quartz_crystal" />».
4. Первая <ItemLink id="storage_bus" /> складывает кристаллы истинного кварца в бочку.
5. Вторая <ItemLink id="storage_bus" /> даёт основной сети доступ ко всем кристаллам истинного кварца в бочке. У неё высокий [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority), чтобы кристаллы возвращались в бочку, а не в основное хранилище.
