---
navigation:
  parent: example-setups/example-setups-index.md
  title: Ферма аметиста
  icon: minecraft:amethyst_shard
---

# Выращивание аметиста

Хотя <ItemLink id="growth_accelerator" /> работает и с аметистом, привычный способ фильтровать [почки истинного кварца](../items-blocks-machines/budding_certus.md) с помощью устройства <ItemLink id="annihilation_plane" /> с почками аметиста не работает. Недозревшие почки истинного кварца дают <ItemLink id="certus_quartz_dust" />, а недозревшие почки аметиста не дают ничего — поэтому плоскость уничтожения всегда будет их ломать: «ничего» сеть может сохранить всегда.

Обойти это можно, зачаровав плоскость уничтожения на «Шёлковое касание». Тогда недозревшие почки аметиста *дают* предмет (сами блоки почек на разных стадиях), и их можно отфильтровать.

Затем <ItemLink id="minecraft:amethyst_cluster" /> нужно снова поставить устройством <ItemLink id="formation_plane" /> и сломать ещё раз устройством <ItemLink id="annihilation_plane" /> без «Шёлкового касания», чтобы получить предметы <ItemLink id="minecraft:amethyst_shard" />.

Учтите: из-за направленности друзы прямо напротив плоскости формирования должна быть сплошная грань блока.

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/amethyst_farm.snbt" />

  <BoxAnnotation color="#dddddd" min="2.7 1 1" max="3 2 2">
        (1) Плоскость уничтожения №1: настроек нет, зачарована на «Шёлковое касание».
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="2 1 1" max="2.3 2 2">
        (2) Плоскость формирования: фильтр — аметистовая друза.
        <ItemImage id="minecraft:amethyst_cluster" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1.3 0.7 1" max="2 1 2">
        (3) Плоскость уничтожения №2: настроек нет, но её можно зачаровать на «Удачу».
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="1 0 1" max="1.3 1 2">
        (4) Шина хранения №1: фильтр — осколок аметиста.
        <ItemImage id="minecraft:amethyst_shard" scale="2" />
  </BoxAnnotation>

  <BoxAnnotation color="#dddddd" min="0 0 .7" max="1 1 1">
        (5) Шина хранения №2: фильтр — осколок аметиста. Приоритет выше, чем у основного хранилища.
        <ItemImage id="minecraft:amethyst_shard" scale="2" />
  </BoxAnnotation>

<DiamondAnnotation pos="0 0.5 0.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

* Первая <ItemLink id="annihilation_plane" /> (1) не имеет настроек, но обязательно должна быть зачарована на «Шёлковое касание».
* <ItemLink id="formation_plane" /> (2) с фильтром: <ItemLink id="minecraft:amethyst_cluster" />.
* Вторая <ItemLink id="annihilation_plane" /> (3) не имеет настроек, но её можно зачаровать на «Удачу».
* Первая <ItemLink id="storage_bus" /> (4) с фильтром: <ItemLink id="minecraft:amethyst_shard" />.
* Вторая <ItemLink id="storage_bus" /> (5) с фильтром: <ItemLink id="minecraft:amethyst_shard" />; её [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority) выше, чем у основного хранилища.

## Как это работает

1. Первая <ItemLink id="annihilation_plane" /> пытается сломать то, что перед ней, но может сломать только <ItemLink id="minecraft:amethyst_cluster" />: единственное хранилище в подсети — <ItemLink id="formation_plane" /> с фильтром «аметистовая друза». Это работает только потому, что плоскость зачарована на «Шёлковое касание», — иначе она могла бы ломать недозревшие почки, ведь они ничего не дают.
2. <ItemLink id="formation_plane" /> ставит друзу на блок напротив себя.
3. Вторая <ItemLink id="annihilation_plane" /> ломает друзу, получая <ItemLink id="minecraft:amethyst_shard" />.
4. Первая <ItemLink id="storage_bus" /> складывает осколки в бочку. Строго говоря, фильтр ей не нужен: вторая плоскость уничтожения должна встречать только полностью выросшие друзы.
5. Вторая <ItemLink id="storage_bus" /> даёт основной сети доступ ко всем осколкам аметиста в бочке. У неё высокий [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority), чтобы осколки возвращались в бочку, а не в основное хранилище.
