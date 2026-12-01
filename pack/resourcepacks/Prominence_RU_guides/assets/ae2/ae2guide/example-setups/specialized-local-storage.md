---
navigation:
  parent: example-setups/example-setups-index.md
  title: Специализированное локальное хранилище
  icon: drive
---

# Специализированное локальное хранилище

С помощью одной из [особенностей интерфейса](../items-blocks-machines/interface.md#special-interactions) [подсеть](../ae2-mechanics/subnetworks.md) может показывать основной сети содержимое своего хранилища, не видя при этом хранилище основной сети и занимая всего 1 [канал](../ae2-mechanics/channels.md).

Это удобно для локального хранилища у какой-нибудь фермы, чтобы предметы не переполняли основное хранилище.

<GameScene zoom="6" interactive={true}>
  <ImportStructure src="../assets/assemblies/local_storage.snbt" />

<BoxAnnotation color="#dddddd" min="4 0 0" max="5 2 1">
        (1) Какой-нибудь способ импорта предметов (в данном случае интерфейс)
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="3 0 0" max="4 1 1">
        (2) Дисковод: в нём несколько ячеек. Ячейки нужно отфильтровать на то, что производит ферма. В ячейки можно вставить карты равномерного распределения и пустотные карты.
        <Row><ItemImage id="item_storage_cell_4k" scale="2" /> <ItemImage id="equal_distribution_card" scale="2" /> <ItemImage id="void_card" scale="2" /></Row>
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="3 1 0" max="4 2 0.3">
        (3) Терминал изготовления: видит содержимое дисковода в подсети, но не хранилище основной сети.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="2 0 0" max="2.3 1 1">
        (4) Интерфейс №2: в настройках по умолчанию.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1.7 0 0" max="2 1 1">
        (5) Шина хранения: приоритет выше, чем у основного хранилища; можно отфильтровать на то, что производит ферма.
  </BoxAnnotation>

<BoxAnnotation color="#dddddd" min="1 1 0" max="2 2 0.3">
        Терминал изготовления: видит и хранилище основной сети, *и* подсеть.
  </BoxAnnotation>

<DiamondAnnotation pos="0 0.5 0.5" color="#00ff00">
        К основной сети
    </DiamondAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

## Настройки

* Первый <ItemLink id="interface" /> (1) просто принимает предметы с вашей фермы и отправляет их в подсеть.
* В устройстве <ItemLink id="drive" /> (2) несколько [ячеек](../items-blocks-machines/storage_cells.md). Ячейки нужно [разметить](../items-blocks-machines/cell_workbench.md) на то, что производит ферма. В ячейки можно вставить карты: <ItemLink id="equal_distribution_card" /> и <ItemLink id="void_card" />.
* Второй <ItemLink id="interface" /> (4) — в настройках по умолчанию.
* У устройства <ItemLink id="storage_bus" /> [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority) выше, чем у основного хранилища. Его можно отфильтровать на то, что производит ферма.

## Как это работает

* <ItemLink id="interface" /> в подсети показывает устройству <ItemLink id="storage_bus" /> в основной сети содержимое устройства <ItemLink id="drive" />. Это значит, что шина хранения может напрямую брать предметы из ячеек дисковода и класть их туда.
* У шины хранения высокий [приоритет](../ae2-mechanics/import-export-storage.md#storage-priority), чтобы предметы возвращались в подсеть, а не в основное хранилище.
* Важно: если ячейки в подсети заполнятся, предметы не перельются в основную сеть. Если ферма ломается, когда выход забит, лишние предметы можно уничтожать картами (<ItemLink id="void_card" />).
* Если ферма производит несколько предметов, карты (<ItemLink id="equal_distribution_card" />) не дадут одному предмету заполнить все ячейки, оставив другие без места.