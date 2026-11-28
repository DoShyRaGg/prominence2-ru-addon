---
navigation:
  parent: ae2-mechanics/ae2-mechanics-index.md
  title: Каналы
  icon: controller
---

# Каналы

[МЭ-сетям](me-network-connections.md) Applied Energistics 2 нужны каналы для работы [устройств](../ae2-mechanics/devices.md), использующих сетевое хранилище и другие сетевые службы. Представьте каналы как USB-кабели ко всем вашим устройствам: у компьютера ограниченное число USB-портов, и подключить к нему можно лишь столько-то устройств. Большинство машин, полноблочные устройства и обычные кабели пропускают не больше 8 каналов. Полноблочные устройства и обычные кабели можно представить как жгут из 8 «проводов-каналов». Однако [плотные кабели](../items-blocks-machines/cables.md#dense-cable) поддерживают до 32 каналов. Передавать 32 канала умеют ещё только <ItemLink id="me_p2p_tunnel" /> и [квантовый сетевой мост](../items-blocks-machines/quantum_bridge.md). Каждый раз, когда устройство занимает канал, представьте, что из жгута вытаскивают один USB-«провод», — очевидно, дальше по линии этого «провода» уже нет.

<GameScene zoom="7" interactive={true}>
  <ImportStructure src="../assets/assemblies/channel_demonstration_1.snbt" />

  <LineAnnotation color="#33ff33" from="1 .4 .7" to="2.4 .4 .7" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="1 .6 .7" to="2.4 .6 .7" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="1 .4 .6" to="2.6 .4 .6" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="1 .6 .6" to="2.6 .6 .6" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="1 .6 .6" to="2.6 .6 .6" alwaysOnTop={true}/>

  <LineAnnotation color="#33ff33" from="2.4 .6 .7" to="2.4 .6 1.5" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="2.4 .4 .7" to="2.4 .4 1.5" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="2.6 .6 .6" to="2.6 .6 1.5" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="2.6 .4 .6" to="2.6 .4 1.5" alwaysOnTop={true}/>

  <LineAnnotation color="#33ff33" from="2.1 .6 1.5" to="2.4 .6 1.5" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="2.6 .4 1.5" to="2.9 .4 1.5" alwaysOnTop={true}/>

  <LineAnnotation color="#33ff33" from="2.6 .6 1.5" to="2.6 .9 1.5" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="2.4 .1 1.5" to="2.4 .4 1.5" alwaysOnTop={true}/>

  <LineAnnotation color="#33ff33" from="1 .6 .4" to="3.5 .6 .4" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="1 .4 .4" to="3.5 .4 .4" alwaysOnTop={true}/>

  <LineAnnotation color="#33ff33" from="3.5 .6 .4" to="3.5 .9 .4" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="3.5 .1 .4" to="3.5 .4 .4" alwaysOnTop={true}/>

  <LineAnnotation color="#33ff33" from="1 .6 .3" to="1.5 .6 .3" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="1 .4 .3" to="1.5 .4 .3" alwaysOnTop={true}/>

  <LineAnnotation color="#33ff33" from="1.5 .6 .3" to="1.5 .9 .3" alwaysOnTop={true}/>
  <LineAnnotation color="#33ff33" from="1.5 .1 .3" to="1.5 .4 .3" alwaysOnTop={true}/>

  <LineAnnotation color="#ff3333" from="3.5 .5 .5" to="5.5 .5 .5" alwaysOnTop={true}>
  Все 8 каналов кабеля заняты, поэтому дисководу канал не достался.
  </LineAnnotation>

  <LineAnnotation color="#993333" from="1 .5 .5" to="1.25 .5 .5" alwaysOnTop={true}/>
  <LineAnnotation color="#993333" from="1.5 .5 .5" to="1.75 .5 .5" alwaysOnTop={true}/>
  <LineAnnotation color="#993333" from="2 .5 .5" to="2.25 .5 .5" alwaysOnTop={true}/>
  <LineAnnotation color="#993333" from="2.5 .5 .5" to="2.75 .5 .5" alwaysOnTop={true}/>
  <LineAnnotation color="#993333" from="3 .5 .5" to="3.25 .5 .5" alwaysOnTop={true}/>

  <DiamondAnnotation pos="3.6 0.5 0.5" color="#ff0000">
        Все 8 каналов кабеля заняты, поэтому дисководу канал не достался.
    </DiamondAnnotation>

  <IsometricCamera yaw="15" pitch="30" />
</GameScene>

Посмотреть, как каналы используются и прокладываются по сети, проще всего с помощью [умных кабелей](../items-blocks-machines/cables.md): на них отображаются пути и загрузка каналов.

Каждый канал потребляет 1⁄128 AE/т за каждый узел, через который проходит. Поэтому, если добавить <ItemLink id="controller" /> в сеть с 8 устройствами и более чем 96 узлами, энергопотребление может даже снизиться, ведь меняется распределение каналов.

Важно: **КАНАЛЫ НИКАК НЕ СВЯЗАНЫ С ЦВЕТОМ КАБЕЛЯ** — цвет кабеля лишь не даёт кабелям соединяться.

## Прокладка каналов

При наличии устройства <ItemLink id="controller" /> каналы прокладываются в 3 этапа. Сначала они идут кратчайшим путём через соседние машины к ближайшему [обычному кабелю](../items-blocks-machines/cables.md) (стеклянному, покрытому или умному). Затем — кратчайшим путём по этому обычному кабелю к ближайшему [плотному кабелю](../items-blocks-machines/cables.md) (плотному или плотному умному). Затем — кратчайшим путём по плотному кабелю к устройству <ItemLink id="controller" />. Если кратчайший путь уже заполнен, некоторые [устройства](devices.md) могут не получить нужные каналы; используйте цветные кабели, тросовые анкеры и туннели, чтобы каналы шли так, как нужно вам.

Например, здесь некоторые дисководы не получают каналы: хотя ёмкости кабелей хватает, каналы стремятся идти кратчайшим путём, перегружая одни кабели и оставляя другие пустыми.

<GameScene zoom="4" interactive={true}>
  <ImportStructure src="../assets/assemblies/channel_path_length_issue.snbt" />

  <LineAnnotation color="#33ff33" from="3 .5 1.4" to="0.4 0.5 1.4" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#33ff33" from="0.4 .5 1.4" to="0.4 0.5 3.6" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#33ff33" from="0.4 0.5 3.6" to="1.4 0.5 3.6" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#33ff33" from="1.4 0.5 3.6" to="1.4 0.5 5" alwaysOnTop={true} thickness="0.05"/>

  <LineAnnotation color="#33ff33" from="3 0.5 3.6" to="1.6 0.5 3.6" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#33ff33" from="1.6 0.5 3.6" to="1.6 0.5 5" alwaysOnTop={true} thickness="0.05"/>

  <LineAnnotation color="#ff3333" from="3 .5 1.6" to="0.6 .5 1.6" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#ff3333" from="0.6 .5 1.6" to="0.6 .5 3.4" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#ff3333" from="0.6 .5 3.4" to="1.4 .5 3.4" alwaysOnTop={true} thickness="0.05"/>

  <LineAnnotation color="#ff3333" from="3 .5 3.4" to="1.6 .5 3.4" alwaysOnTop={true} thickness="0.05"/>

  <BoxAnnotation color="#dddddd" min="1.2 0.2 3.2" max="1.8 0.8 3.8" alwaysOnTop={true} thickness="0.05">
        Здесь пытаются пройти больше 8 каналов, поэтому часть отсекается.
  </BoxAnnotation>

  <IsometricCamera yaw="90" pitch="90" />

</GameScene>

Это можно исправить, аккуратнее ограничив пути, по которым могут идти каналы. Сети должны быть древовидными (или кустистыми). Петель и неоднозначных путей каналов нужно избегать.

<GameScene zoom="4" interactive={true}>
  <ImportStructure src="../assets/assemblies/channel_path_length_issue_fix.snbt" />

  <LineAnnotation color="#33ff33" from="3 .5 1.4" to="0.4 0.5 1.4" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#33ff33" from="0.4 .5 1.4" to="0.4 0.5 5.6" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#33ff33" from="0.4 0.5 5.6" to="1 0.5 5.6" alwaysOnTop={true} thickness="0.05"/>

  <LineAnnotation color="#33ff33" from="3 0.5 3.6" to="1.6 0.5 3.6" alwaysOnTop={true} thickness="0.05"/>
  <LineAnnotation color="#33ff33" from="1.6 0.5 3.6" to="1.6 0.5 5" alwaysOnTop={true} thickness="0.05"/>

  <IsometricCamera yaw="90" pitch="90" />

</GameScene>

## Сети без регулятора

Сеть без устройства <ItemLink id="controller" /> считается «сетью без регулятора» и поддерживает до 8 устройств, использующих каналы. Если устройств больше 8, все они в сети отключатся; придётся либо убрать лишние устройства, либо добавить <ItemLink id="controller" />.

В отличие от сетей с регулятором, [умные кабели](../items-blocks-machines/cables.md) в сети без регулятора показывают число каналов, занятых во всей сети, а не число каналов, проходящих по конкретному кабелю.

В сети без регулятора каждое устройство занимает 1 канал на всю сеть — это сильно отличается от того, как <ItemLink id="controller" /> распределяет каналы по кратчайшему пути.

## Проектирование

Как уже говорилось в разделе [о прокладке каналов](channels.md#channel-routing), сеть лучше строить древовидной: плотные кабели расходятся от регулятора, обычные — от плотных, а [устройства](../ae2-mechanics/devices.md) висят на обычных кабелях группами по 8 и меньше.

Вот пример того, как делать не надо:

Проследим пути каналов:

1. Сразу справа от регулятора мы упираемся в 8 каналов, потому что дисковод ведёт себя как обычный кабель. Но поскольку умного кабеля здесь нет, мы не видим, сколько каналов занято. Осталось 8 каналов.
2. Дисковод занимает канал. Осталось 7.
3. 2 канала уходят вверх к терминалам. Осталось 5.
4. Дальше вправо интерфейс занимает ещё канал. Осталось 4.
5. 1 канал уходит вверх к поставщику шаблонов. Осталось 3.
6. Дальше вправо 1 канал уходит вверх к шине импорта. Осталось 2.
7. Группе поставщиков шаблонов, питающих сборщики, достаётся лишь 2 канала, так что 2 поставщика остаются без каналов.

В итоге ошибка — в узком месте для каналов и в том, что никто не продумал, как каналы будут распределяться.

<GameScene zoom="4" interactive={true}>
  <ImportStructure src="../assets/assemblies/bad_network_structure.snbt" />

<LineAnnotation color="#33ff33" from="6.5 .5 1.5" to="6 .5 1.5" alwaysOnTop={true} thickness="0.4">
  32 канала
</LineAnnotation>

<LineAnnotation color="#33ff33" from="6 .5 1.5" to="5.5 .5 1.5" alwaysOnTop={true} thickness="0.2">
  8 каналов
</LineAnnotation>

<LineAnnotation color="#33ff33" from="5.5 .5 1.5" to="5.5 1.5 1.5" alwaysOnTop={true} thickness="0.1">
  2 канала
</LineAnnotation>

<LineAnnotation color="#33ff33" from="5.5 .5 1.5" to="5.5 .3 1.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="5.5 1.5 1.5" to="5.5 2.5 1.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="5.5 2.5 1.5" to="5.5 2.5 1.1" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="5.5 .5 1.5" to="4.5 .5 1.5" alwaysOnTop={true} thickness="0.158">
  5 каналов
</LineAnnotation>

<LineAnnotation color="#33ff33" from="4.5 .5 1.5" to="4.5 .3 1.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="4.5 .5 1.5" to="4.5 1.5 1.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="4.5 .5 1.5" to="3.5 .5 1.5" alwaysOnTop={true} thickness="0.122">
  3 канала
</LineAnnotation>

<LineAnnotation color="#33ff33" from="3.5 .5 1.5" to="3.5 2.5 1.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="3.5 2.5 1.5" to="3.7 2.5 1.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="3.5 .5 1.5" to="1.5 .5 1.5" alwaysOnTop={true} thickness="0.1">
  2 канала
</LineAnnotation>

<LineAnnotation color="#33ff33" from="1.5 0.5 1.5" to="1.5 0.3 1.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="1.5 0.5 1.5" to="0.5 0.5 1.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#33ff33" from="0.5 0.5 1.5" to="0.5 0.5 0.5" alwaysOnTop={true} thickness="0.071">
  1 канал
</LineAnnotation>

<LineAnnotation color="#ff3333" from="0.5 1.5 1.5" to="0.5 1.3 1.5" alwaysOnTop={true} thickness="0.071">
  нет каналов
</LineAnnotation>

<LineAnnotation color="#ff3333" from="1.5 1.5 0.5" to="1.5 1.3 0.5" alwaysOnTop={true} thickness="0.071">
  нет каналов
</LineAnnotation>

  <IsometricCamera yaw="195" pitch="30" />
</GameScene>

---

А вот пример хорошей структуры:

<GameScene zoom="2.5" interactive={true}>
  <ImportStructure src="../assets/assemblies/treelike_network_structure.snbt" />

    <BoxAnnotation color="#dddddd" min="6.9 0 4.9" max="9.1 4 7.1" thickness="0.05">
        Обратите внимание: поставщики шаблонов разбиты на отдельные группы по 8.
    </BoxAnnotation>

    <BoxAnnotation color="#dddddd" min="5 4 4" max="8 5 5" thickness="0.05">
        Если сходятся два обычных кабеля, полностью занятых каналами, нужен плотный кабель.
    </BoxAnnotation>

    <BoxAnnotation color="#dddddd" min="5 0 13" max="8 1 14" thickness="0.05">
        Разные цвета кабелей не дают соседним кабелям соединяться.
    </BoxAnnotation>


  <IsometricCamera yaw="315" pitch="30" />
</GameScene>

## Режимы каналов

В AE2 10.0.0 для Minecraft 1.18 появились настройки, меняющие поведение каналов AE2 в мире. В общем разделе конфигурации есть параметр (`channels`), который за это отвечает, а операторы могут менять режим и конфиг прямо в игре командой. Команда `/ae2 channelmode <mode>` меняет режим, `/ae2 channelmode` показывает текущий. При смене режима в игре все существующие сети перезагружаются и сразу начинают работать по-новому.

Так вернулась и улучшилась настройка, которая была в Minecraft 1.12: теперь есть варианты для игроков, которым хочется игры поспокойнее, но без полного удаления механики.

В таблице ниже перечислены режимы, доступные и в конфигурации, и в команде.

| Значение | Описание |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `default` | Стандартный режим: пропускная способность кабелей и сетей без регулятора — как описано в этом руководстве |
| `x2` | Все пропускные способности удвоены (16 в обычном кабеле, 64 в плотном, сети без регулятора — 16 каналов) |
| `x3` | Все пропускные способности утроены (24 в обычном кабеле, 92 в плотном, сети без регулятора — 24 канала) |
| `x4` | Все пропускные способности учетверены (32 в обычном кабеле, 128 в плотном, сети без регулятора — 32 канала) |
| `infinite` | Ограничения каналов сняты полностью. Регуляторы по-прежнему *значительно* снижают энергопотребление сетей. Умные кабели переключаются только между «полностью выключен» (каналов нет) и «полностью включён» (1 канал и больше). |