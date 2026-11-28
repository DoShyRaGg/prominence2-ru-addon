# Quests for the content mods added on 2026-11-25 (and Deeper and Darker). Each cq_* chapter is a SECTION that
# merge_chapters.py folds into a themed chapter (create add-ons, living world, bestiary, tools, atlas, gear, arcane arts).
# usage (from minecraft/): python -X utf8 ru_translation_tools/content_quests.py, then merge_chapters.py, quests.py, build.py.
# Rerunning keeps quest ids (new_quests_ids.json), so player progress survives.
import glob, re, sys, zipfile
from quest_lib import *

TUT, ADV, LIFE, TECH, MAGIC = '5EA21B61C2E147CB', '3E586F2160161EEA', '170A3A84B9870F64', '49D52BD6447C5CC0', '244F516C4853FD2F'
CBC, DECO, CC, SD = 'createbigcannons:', 'createdeco:', 'computercraft:', 'storagedrawers:'
SP, HA, EO, RC, II = 'species:', 'hybrid_aquatic:', 'endermanoverhaul:', 'rottencreatures:', 'illagerinvasion:'
SPL, BF, DD, BZ, IA = 'spelunkery:', 'bountiful:', 'deeperdarker:', 'the_bumblezone:', 'immersive_armors:'
SPC, HEX, ARC = 'spectrum:', 'hexcasting:', 'arcanuscontinuum:'
LAYOUT = {'r1': 2.6, 'd': 1.5, 'gap': 1.2}

# --- Create add-ons: big cannons, deco, computers
create = [
    Q('cq.create', [check('Got it', 'Понятно')], [50], title=('&6&lArtillery, Decor and Computers', '&6&lАртиллерия, декор и компьютеры'),
      icon=CBC + 'cannon_mount', shape='gear',
      desc=[('Three more Create companions: Create Big Cannons builds real artillery from cast metal, Create Deco adds industrial building blocks, and CC: Tweaked brings programmable computers and robots.',
             'Ещё три спутника Create: Create Big Cannons строит настоящую артиллерию из литого металла, Create Deco добавляет промышленные строительные блоки, а CC: Tweaked — программируемые компьютеры и роботов.')]),
    Q('cbc.cast_iron', [item(CBC + 'cast_iron_ingot')], [75], title=('Cast Iron', 'Чугун'), deps=['cq.create'],
      desc=[('Press an iron ingot together with coal in a heated basin (Create compacting) to get cast iron - the metal of the first cannons. Bronze (copper with tin or zinc, mixed with heat) and steel come later.',
             'Спрессуйте железный слиток с углём в чане с подогревом (прессование Create) — получится чугун, металл первых пушек. Бронза (медь с оловом или цинком, смешанная при нагреве) и сталь — позже.')]),
    Q('cbc.mount', [item(CBC + 'cannon_mount')], [100], title=('Cannon Mount', 'Лафет'), deps=['cbc.cast_iron'],
      desc=[('Every big cannon stands on a mount. Feed it rotation to aim: one shaft turns it, another raises the barrel.',
             'Любая большая пушка стоит на лафете. Подайте на него вращение, чтобы наводить: один вал поворачивает, другой поднимает ствол.')]),
    Q('cbc.barrel', [anyof(CBC + 'cast_iron_cannon_barrel', CBC + 'bronze_cannon_barrel', CBC + 'built_up_steel_cannon_barrel'),
                     anyof(CBC + 'cast_iron_sliding_breech', CBC + 'cast_iron_quickfiring_breech', CBC + 'bronze_quickfiring_breech')],
      [150], title=('Barrel and Breech', 'Ствол и казённик'), icon=CBC + 'cast_iron_cannon_barrel', deps=['cbc.mount'],
      desc=[('A cannon is assembled block by block: breech, chamber, then barrels. Cast parts in moulds from molten metal or bore them with the Cannon Drill; built-up steel and nethersteel cannons are layered with the Cannon Builder.',
             'Пушка собирается поблочно: казённик, камера, затем стволы. Отливайте детали в формах из расплавленного металла или высверливайте пушечным сверлом; составные стальные и незерстальные пушки наращиваются пушечным сборщиком.')]),
    Q('cbc.ammo', [anyof(CBC + 'he_shell', CBC + 'solid_shot', CBC + 'shrapnel_shell'), item(CBC + 'powder_charge')], [150],
      title=('Shells and Powder', 'Снаряды и порох'), icon=CBC + 'he_shell', deps=['cbc.barrel'],
      desc=[('Load powder charges first, then the shell. More charges throw farther but can burst a weak barrel. High-explosive shells need a fuze.',
             'Сначала заряжайте пороховые заряды, потом снаряд. Больше зарядов — дальше выстрел, но слабый ствол может разорвать. Фугасным снарядам нужен взрыватель.')]),
    Q('cbc.autocannon', [anyof(CBC + 'cast_iron_autocannon_breech', CBC + 'bronze_autocannon_breech', CBC + 'steel_autocannon_breech')], [200],
      title=('Autocannon', 'Автопушка'), deps=['cbc.ammo'],
      desc=[('Autocannons fire small rounds quickly from an ammo container - good for defending a base.',
             'Автопушки быстро стреляют мелкими снарядами из ящика с боеприпасами — хороши для обороны базы.')]),
    Q('deco.catwalk', [anyof(DECO + 'andesite_catwalk', DECO + 'brass_catwalk', DECO + 'copper_catwalk', DECO + 'iron_catwalk')], [50],
      title=('&eCreate Deco: &fCatwalks', '&eCreate Deco: &fмостки'), icon=DECO + 'brass_catwalk', deps=['cq.create'],
      desc=[('Create Deco adds catwalks, hulls, sheet metal, mesh fences, placards, decals and coloured bricks in the style of your factory. Most are cut on a stonecutter or Mechanical Saw.',
             'Create Deco добавляет мостки, корпуса, листовой металл, сетчатые заборы, таблички, наклейки и цветной кирпич в стиле вашего завода. Большинство режется на камнерезе или механической пиле.')]),
    Q('deco.industrial_iron', [item(DECO + 'industrial_iron_ingot')], [50], title=('Industrial Iron', 'Промышленное железо'), deps=['deco.catwalk'],
      desc=[('Industrial iron is smelted from iron in a blast furnace and makes the darker metal blocks.',
             'Промышленное железо выплавляется из железа в доменной печи и идёт на тёмные металлические блоки.')]),
    Q('cc.computer', [item(CC + 'computer_normal')], [100], title=('&bCC: Tweaked: &fComputer', '&bCC: Tweaked: &fкомпьютер'), deps=['cq.create'],
      desc=[('A computer runs Lua programs: type "help" to start, "edit" to write a script. With modems it controls redstone, Create machines and other computers.',
             'Компьютер выполняет программы на Lua: наберите «help», чтобы начать, «edit» — чтобы написать скрипт. С модемами он управляет редстоуном, машинами Create и другими компьютерами.')]),
    Q('cc.turtle', [item(CC + 'turtle_normal')], [150], title=('Turtle', 'Черепашка'), deps=['cc.computer'],
      desc=[('A turtle is a computer on legs: give it a pickaxe and a program and it mines, builds or farms on its own.',
             'Черепашка — компьютер на ножках: дайте ей кирку и программу, и она сама копает, строит или фермерствует.')]),
    Q('cc.monitor', [item(CC + 'monitor_advanced')], [100], title=('Monitor', 'Монитор'), deps=['cc.computer'],
      desc=[('Place several advanced monitors side by side to get one big colour screen for dashboards.',
             'Поставьте несколько продвинутых мониторов рядом — получится один большой цветной экран для панелей.')]),
]

# --- Living world: new creatures
creatures = [
    Q('cq.creatures', [check('Got it', 'Понятно')], [50], title=('&a&lNew Creatures', '&a&lНовые существа'), icon=SP + 'birt_egg', shape='circle',
      desc=[('Species adds odd beasts to the overworld: wraptors that nest in cliffs, birts that build dwellings, crunchers that eat bones, springlings, treepers and more.',
             'Species добавляет странных зверей в Верхний мир: врапторов, гнездящихся в скалах, биртов, строящих жилища, хрустунов, поедающих кости, пружинников, древоперов и других.'),
            ('Hybrid Aquatic fills seas and rivers with over a hundred fish, sharks, crabs and deep-sea horrors. Endermen now come in biome variants, each with its own pearl.',
             'Hybrid Aquatic населяет моря и реки сотней с лишним рыб, акул, крабов и глубинных чудовищ. Эндермены теперь бывают биомными, у каждого своя жемчужина.')]),
    Q('cr.species_egg', [anyof(SP + 'birt_egg', SP + 'cruncher_egg', SP + 'cracked_wraptor_egg')], [75], title=('Strange Eggs', 'Странные яйца'),
      icon=SP + 'cruncher_egg', deps=['cq.creatures'],
      desc=[('Birts lay eggs in their dwellings, crunchers hatch from eggs found in the deep. Some of these creatures can be tamed or bred.',
             'Бирты откладывают яйца в своих жилищах, хрустуны вылупляются из яиц, найденных в глубинах. Некоторых из этих существ можно приручить или разводить.')]),
    Q('cr.net', [item(HA + 'fishing_net')], [75], title=('&bHybrid Aquatic: &fFishing Net', '&bHybrid Aquatic: &fрыболовная сеть'), deps=['cq.creatures'],
      desc=[('Catch small fish alive with the net and keep them in aquariums or buckets.', 'Ловите мелкую рыбу живьём сетью и держите её в аквариумах или вёдрах.')]),
    Q('cr.diving', [anyof(HA + 'diving_helmet', HA + 'reinforced_diving_helmet', HA + 'glowing_diving_helmet')], [100], title=('Diving Gear', 'Водолазное снаряжение'),
      icon=HA + 'diving_helmet', deps=['cr.net'],
      desc=[('A diving suit lets you stay at depth for long; the glowing one lights the dark trenches where anglerfish hunt.',
             'Водолазный костюм позволяет долго находиться на глубине; светящийся освещает тёмные впадины, где охотятся удильщики.')]),
    Q('cr.shark_tooth', [item(HA + 'shark_tooth')], [100], title=('Shark Tooth', 'Зуб акулы'), deps=['cr.diving'],
      desc=[('Sharks drop teeth used for sharp tools and weapons. Mind the hungry ones - they bite hard.',
             'Акулы роняют зубы, из которых делают острые инструменты и оружие. Осторожнее с голодными — кусаются больно.')]),
    Q('cr.pearl', [anyof(*(EO + p for p in ('ancient_pearl', 'bubble_pearl', 'corrupted_pearl', 'crimson_pearl', 'icy_pearl', 'soul_pearl', 'summoner_pearl', 'warped_pearl')))],
      [100], title=('Biome Pearls', 'Биомные жемчужины'), icon=EO + 'soul_pearl', deps=['cq.creatures'],
      desc=[('Variant endermen drop pearls with their own powers: icy pearls freeze, bubble pearls carry you through water, soul pearls bring back what you threw.',
             'Биомные эндермены роняют жемчужины с особыми свойствами: ледяные замораживают, пузырьковые проносят сквозь воду, жемчужины душ возвращают брошенное.')]),
]

# --- Bestiary: monsters and bosses
monsters = [
    Q('cq.monsters', [check('Got it', 'Понятно')], [50], title=('&c&lNew Threats', '&c&lНовые угрозы'), icon=RC + 'dead_beard_head', shape='circle',
      desc=[('Rotten Creatures brings biome zombies: burned husks in the Nether, frostbitten in the snow, swampy ones in marshes, mummies in deserts, undead miners deep down - and two bosses, the pirate Dead Beard and the Immortal.',
             'Rotten Creatures добавляет биомных зомби: обгоревших в Незере, обмороженных в снегах, болотных, мумий в пустынях, мертвецов-шахтёров в глубинах — и двух боссов: пирата Мёртвую Бороду и Бессмертного.'),
            ('Illager Invasion sends new illagers: bashers with shields, provokers, inquisitors, firecallers and sorcerers. Their forts and towers hide loot, and the Invoker waits in the labyrinth.',
             'Illager Invasion приводит новых разбойников: башеров со щитами, провокаторов, инквизиторов, огнезовов и колдунов. Их форты и башни хранят добычу, а в лабиринте ждёт Призыватель.')]),
    Q('mo.frostbitten', [kill(RC + 'frostbitten', 'Kill a Frostbitten', 'Убейте обмороженного')], [100], title=('Frozen Dead', 'Мёрзлые мертвецы'),
      icon=RC + 'frostbitten_head', deps=['cq.monsters'],
      desc=[('Frostbitten roam snowy biomes and slow you with frost. Their frozen flesh is safer to eat than rotten flesh.',
             'Обмороженные бродят по снежным биомам и замедляют морозом. Их мёрзлая плоть безопаснее гнилой.')]),
    Q('mo.dead_beard', [kill(RC + 'dead_beard', 'Defeat Dead Beard', 'Победите Мёртвую Бороду')], [500], title=('&6Dead Beard', '&6Мёртвая Борода'),
      icon=RC + 'dead_beard_head', deps=['mo.frostbitten'],
      desc=[('The undead pirate captain guards a treasure chest on the shore. He calls his crew and throws TNT barrels.',
             'Капитан пиратов-мертвецов стережёт сундук с сокровищами на берегу. Он зовёт команду и швыряет бочки с динамитом.')]),
    Q('mo.immortal', [kill(RC + 'immortal', 'Defeat the Immortal', 'Победите Бессмертного')], [500], title=('&6The Immortal', '&6Бессмертный'),
      icon=RC + 'immortal_head', deps=['mo.frostbitten'],
      desc=[('A zombie that keeps getting up. Only a decisive blow finishes it.', 'Зомби, который снова и снова поднимается. Добить его можно только решающим ударом.')]),
    Q('mo.platinum', [item(II + 'platinum_chunk')], [100], title=('Platinum Chunk', 'Кусок платины'), deps=['cq.monsters'],
      desc=[('Illager forts and towers hold platinum chunks; pressed into sheets they reinforce tools.', 'Форты и башни разбойников хранят куски платины; спрессованные в листы, они укрепляют инструменты.')]),
    Q('mo.imbuing', [item(II + 'imbuing_table')], [200], title=('Imbuing Table', 'Стол наполнения'), deps=['mo.platinum'],
      desc=[('The imbuing table raises an enchantment on a book one level above its normal maximum, at the cost of hallowed gems and essence.',
             'Стол наполнения поднимает чары на книге на уровень выше обычного предела ценой освящённых самоцветов и эссенции.')]),
    Q('mo.invoker', [kill(II + 'invoker', 'Defeat the Invoker', 'Победите Призывателя')], [600], title=('&6The Invoker', '&6Призыватель'),
      icon=II + 'invoker_spawn_egg', deps=['mo.platinum'],
      desc=[('The Invoker rules the illager labyrinth. He teleports, summons fangs and shields himself - bring ranged weapons.',
             'Призыватель правит лабиринтом разбойников. Он телепортируется, вызывает клыки и закрывается щитом — берите оружие дальнего боя.')]),
]

# --- Tools and tricks: Spelunkery, drawers, bounty board
tools = [
    Q('cq.tools', [check('Got it', 'Понятно')], [50], title=('&e&lCaver\'s Kit', '&e&lСнаряжение спелеолога'), icon=SPL + 'depth_gauge', shape='circle',
      desc=[('Spelunkery adds caving tools and new ore variants in andesite, diorite, granite and tuff. Ores still drop as usual here: the mod\'s raw nuggets and rough gems are switched off so Create, the Alloy Forge and the machines keep one ore chain.',
             'Spelunkery добавляет снаряжение для пещер и новые варианты руд в андезите, диорите, граните и туфе. Руды здесь дропаются как обычно: самородки и необработанные камни мода выключены, чтобы у Create, плавильни и машин осталась одна цепочка переработки.')]),
    Q('tl.hammer', [anyof(SPL + 'flint_hammer_and_chisel', SPL + 'iron_hammer_and_chisel', SPL + 'diamond_hammer_and_chisel', SPL + 'netherite_hammer_and_chisel')],
      [75], title=('Hammer and Chisel', 'Молоток и зубило'), icon=SPL + 'flint_hammer_and_chisel', deps=['cq.tools'],
      desc=[('Hold right-click on stone to carve tunnels without breaking ores, or on an ore to chip it out whole.',
             'Удерживайте ПКМ по камню, чтобы прорубать ходы, не ломая руду, или по руде — чтобы выбить её целиком.')]),
    Q('tl.depth', [item(SPL + 'depth_gauge')], [50], title=('Depth Gauge', 'Глубиномер'), deps=['cq.tools'],
      desc=[('Shows your height - diamonds lie deep, near the bottom of the world.', 'Показывает вашу высоту: алмазы лежат глубоко, у дна мира.')]),
    Q('tl.echo_fork', [item(SPL + 'echo_fork')], [100], title=('Echo Fork', 'Эхо-камертон'), deps=['tl.depth'],
      desc=[('Tuned to an ore, the echo fork makes that ore glow through stone nearby.', 'Настроенный на руду эхо-камертон подсвечивает её сквозь камень поблизости.')]),
    Q('tl.drawers', [item(SD + 'oak_full_drawers_1')], [50], title=('&bStorage Drawers', '&bЯщики-хранилища'), deps=['cq.tools'],
      desc=[('A drawer holds many stacks of one item and shows it on the front. Click to insert, punch to take a stack.',
             'Ящик хранит много стаков одного предмета и показывает его на лицевой стороне. ПКМ — положить, удар — забрать стак.')]),
    Q('tl.controller', [item(SD + 'controller')], [100], title=('Drawer Controller', 'Контроллер ящиков'), deps=['tl.drawers'],
      desc=[('Place a controller next to a wall of drawers: insert into it and items find their drawer. Upgrades raise capacity; AE2 storage buses read drawers too.',
             'Поставьте контроллер рядом со стеной ящиков: кладите в него, и предметы сами найдут свой ящик. Улучшения повышают вместимость; шины хранения AE2 тоже видят ящики.')]),
    Q('tl.bounty', [item(BF + 'bountyboard')], [100], title=('&6Bounty Board', '&6Доска заказов'), deps=['cq.tools'],
      desc=[('Villages may have a bounty board; you can also craft one. It offers timed jobs - bring items or hunt monsters, including the new illagers and zombies - for rewards.',
             'В деревнях бывает доска заказов, её можно и скрафтить. Она предлагает задания на время — принести предметы или поохотиться на монстров, включая новых разбойников и зомби — за награду.')]),
]

# --- Atlas: other worlds
worlds = [
    Q('cq.worlds', [check('Got it', 'Понятно')], [50], title=('&d&lBeyond the Map', '&d&lЗа краем карты'), icon=DD + 'heart_of_the_deep', shape='circle',
      desc=[('Two new dimensions open with this update: the Otherside below the ancient cities and the Bumblezone inside every bee nest. Spectrum\'s Deeper Down waits even lower - see Arcane Arts.',
             'С этим обновлением открываются два новых измерения: Иная сторона под древними городами и Шмелиная зона внутри каждого улья. Ещё ниже ждёт Нижняя Глубь из Spectrum — см. «Тайные искусства».')]),
    Q('wd.heart', [item(DD + 'heart_of_the_deep')], [300], title=('Heart of the Deep', 'Сердце глубин'), deps=['cq.worlds'],
      desc=[('The Warden drops its heart. Use it on the reinforced deepslate frame in the middle of an ancient city (clear the sculk veins first) to open a portal to the Otherside.',
             'Хранитель роняет своё сердце. Используйте его на раме из укреплённого глубинного сланца в центре древнего города (сначала уберите скалковые жилы) — откроется портал на Иную сторону.'),
            ('Spare portal frames exist only in the basements of the ancient temples there - remember where you came in.',
             'Запасные рамки портала есть только в подвалах тамошних древних храмов — запомните, где вошли.')]),
    Q('wd.echo', [item(DD + 'reinforced_echo_shard')], [200], title=('Reinforced Echo Shard', 'Укреплённый осколок эха'), deps=['wd.heart'],
      desc=[('Reinforced echo shards upgrade netherite gear to Warden gear on a smithing table.', 'Укреплённые осколки эха превращают незеритовое снаряжение в снаряжение хранителя на кузнечном столе.')]),
    Q('wd.warden_helmet', [item(DD + 'warden_helmet')], [300], title=('Warden Helmet', 'Шлем хранителя'), deps=['wd.echo'],
      desc=[('The Warden helmet removes Darkness and Blindness, the boots silence your footsteps for sculk. A Potion of Sculk Affinity hides you from every sensor for a while.',
             'Шлем хранителя снимает Тьму и Слепоту, ботинки глушат ваши шаги для скалка. Зелье скалковой близости на время прячет от всех датчиков.')]),
    Q('wd.bumblezone', [anyof(BZ + 'bee_bread', BZ + 'honey_crystal_shards', BZ + 'pollen_puff')], [150], title=('&eThe Bumblezone', '&eШмелиная зона'),
      icon=BZ + 'bee_bread', deps=['cq.worlds'],
      desc=[('Throw an ender pearl at a bee nest or beehive to enter the Bumblezone, a dimension of honeycomb. Bees there turn angry if you take honey without protection; essences and the Bee Queen\'s trades reward careful visitors.',
             'Бросьте жемчуг Края в пчелиное гнездо или улей, чтобы попасть в Шмелиную зону — измерение из сот. Пчёлы злятся, если брать мёд без защиты; эссенции и обмен с Пчелиной королевой награждают осторожных.')]),
]

# --- Gear: Immersive Armors
gear = [
    Q('gr.immersive', [anyof(*(IA + m + '_chestplate' for m in ('bone', 'wither', 'warrior', 'heavy', 'robe', 'slime', 'divine', 'prismarine', 'emerald', 'wooden', 'steampunk')))],
      [100], title=('&b&lImmersive Armors', '&b&lБроня Immersive Armors'), icon=IA + 'warrior_chestplate', shape='circle',
      desc=[('Eleven armor sets with their own tricks: bone armor scares skeletons, heavy armor shrugs off knockback, slime armor bounces, divine armor blocks a hit now and then, robes boost magic.',
             'Одиннадцать комплектов брони со своими приёмами: костяная пугает скелетов, тяжёлая не даёт себя отбросить, слизневая пружинит, божественная иногда блокирует удар, мантии усиливают магию.'),
            ('Like other armor they take Tierify qualities and Zenith affixes.', 'Как и другая броня, они получают качества Tierify и аффиксы Zenith.')]),
]

# --- Arcane arts: Spectrum, Hex Casting, Arcanus
magic = [
    Q('ma.start', [check('Got it', 'Понятно')], [50], title=('&5&lArcane Arts', '&5&lТайные искусства'), icon=SPC + 'paintbrush', shape='circle',
      desc=[('Three magic systems that stand apart from the class spells: Spectrum (colour and gemstones), Hex Casting (spells drawn as patterns) and Arcanus (spells you assemble yourself). Their power does not use Spell Power attributes.',
             'Три магические системы в стороне от классовых заклинаний: Spectrum (цвет и самоцветы), Hex Casting (заклинания, начерченные узорами) и Arcanus (заклинания, собранные своими руками). Их сила не зависит от атрибутов силы заклинаний.')]),
    Q('ma.shards', [anyof(SPC + 'topaz_shard', SPC + 'citrine_shard', 'minecraft:amethyst_shard')], [75], title=('&dSpectrum: &fGemstone Shards', '&dSpectrum: &fосколки самоцветов'),
      icon=SPC + 'topaz_shard', deps=['ma.start'],
      desc=[('Spectrum begins with topaz and citrine geodes deep underground, next to amethyst. The shards make pigments, and colour powers everything in this mod.',
             'Spectrum начинается с жеод топаза и цитрина глубоко под землёй, рядом с аметистами. Из осколков делают пигменты, а цвет питает всё в этом моде.')]),
    Q('ma.paintbrush', [item(SPC + 'paintbrush')], [100], title=('Paintbrush', 'Кисть'), deps=['ma.shards'],
      desc=[('The paintbrush colours blocks and reveals the Pigment Pedestal recipe. Open the Guidebook - it unlocks pages as you progress.',
             'Кисть окрашивает блоки и открывает рецепт пьедестала пигментов. Загляните в путеводитель — его страницы открываются по мере продвижения.')]),
    Q('ma.hex_staff', [anyof(*(HEX + 'staff/' + w for w in ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'crimson', 'warped', 'bamboo', 'edified')))],
      [100], title=('&3Hex Casting: &fStaff', '&3Hex Casting: &fпосох'), icon=HEX + 'staff/oak', deps=['ma.start'],
      desc=[('Right-click with a staff to open a hex grid and draw patterns: each pattern is a word of a spell. Amethyst is the fuel; the Hex Notebook teaches the patterns.',
             'ПКМ посохом открывает сетку, на которой рисуют узоры: каждый узор — слово заклинания. Топливо — аметист; узоры объясняет записная книжка.')]),
    Q('ma.charged_amethyst', [item(HEX + 'charged_amethyst')], [150], title=('Charged Amethyst', 'Заряженный аметист'), deps=['ma.hex_staff'],
      desc=[('Charged amethyst holds the most media. Store spells in foci and trinkets to cast them in one click.',
             'Заряженный аметист вмещает больше всего силы. Сохраняйте заклинания в фокусах и безделушках, чтобы применять их в один клик.')]),
    Q('ma.arcanus_book', [item(ARC + 'compendium_arcanus')], [75], title=('&9Arcanus: &fCompendium', '&9Arcanus: &fкомпендиум'), deps=['ma.start'],
      desc=[('The Compendium Arcanus explains mana, staffs and spell building. Wizard towers keep spare copies and robes.',
             'Компендиум Arcanus объясняет ману, посохи и сборку заклинаний. В башнях волшебников есть запасные экземпляры и мантии.')]),
    Q('ma.arcanus_staff', [anyof(*(ARC + s + '_staff' for s in ('wooden', 'crystal', 'divination', 'crescent', 'ancient', 'mind')))], [100],
      title=('Arcane Staff', 'Магический посох'), icon=ARC + 'wooden_staff', deps=['ma.arcanus_book'],
      desc=[('Write a spell in the spell book from shapes and effects, then cast it through a staff. Better staffs hold more mana.',
             'Запишите заклинание в книгу из форм и эффектов, затем применяйте через посох. Лучшие посохи вмещают больше маны.')]),
    Q('ma.arcane_workbench', [item(ARC + 'arcane_workbench')], [150], title=('Arcane Workbench', 'Магический верстак'), deps=['ma.arcanus_staff'],
      desc=[('The arcane workbench dyes and upgrades staffs and wizard gear.', 'Магический верстак окрашивает и улучшает посохи и одежду волшебника.')]),
]


def check_items(*groups):
    known = set()
    for j in glob.glob('mods/*.jar'):
        try:
            z = zipfile.ZipFile(j)
        except Exception:
            continue
        for n in z.namelist():
            m = re.match(r'assets/([^/]+)/models/item/(.+)\.json$', n)
            if m:
                known.add('%s:%s' % m.groups())
    missing = set()

    def walk(v):
        if isinstance(v, dict):
            for k, x in v.items():
                if k in ('item', 'id', 'icon') and isinstance(x, str) and ':' in x and not x.startswith(('itemfilters:', 'ftbquests:', 'minecraft:')):
                    if x not in known:
                        missing.add(x)
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    for g in groups:
        walk(g)
    return missing


miss = check_items(create, creatures, monsters, tools, worlds, gear, magic)
# anyof lists may name optional variants (not every wood has a staff): drop only those, keep the quest
for g in (create, creatures, monsters, tools, worlds, gear, magic):
    for q in g:
        for tk in q['tasks']:
            it = tk.get('item')
            if isinstance(it, dict) and it.get('id') == 'itemfilters:or':
                it['tag']['items'] = [x for x in it['tag']['items'] if x['id'] not in miss]
single = set()
for g in (create, creatures, monsters, tools, worlds, gear, magic):
    for q in g:
        for tk in q['tasks']:
            if isinstance(tk.get('item'), str) and tk['item'] in miss:
                single.add(tk['item'])
        if q.get('icon') in miss:
            single.add(q['icon'])
if single:
    sys.exit('missing items: %s' % sorted(single))
print('optional variants not present:', sorted(miss - single))

chapter('cq_create', TECH, 90, CBC + 'cannon_mount', ('Artillery, Decor and Computers', 'Артиллерия, декор и компьютеры'), create, layout=LAYOUT)
chapter('cq_creatures', ADV, 90, SP + 'birt_egg', ('New Creatures', 'Новые существа'), creatures, layout=LAYOUT)
chapter('cq_monsters', ADV, 90, RC + 'dead_beard_head', ('New Threats', 'Новые угрозы'), monsters, layout=LAYOUT)
chapter('cq_tools', TUT, 90, SPL + 'depth_gauge', ('Caver\'s Kit', 'Снаряжение спелеолога'), tools, layout=LAYOUT)
chapter('cq_worlds', ADV, 90, DD + 'heart_of_the_deep', ('Beyond the Map', 'За краем карты'), worlds, layout=LAYOUT)
chapter('cq_gear', TUT, 90, IA + 'warrior_chestplate', ('Immersive Armors', 'Броня Immersive Armors'), gear, layout=LAYOUT)
chapter('cq_magic', MAGIC, 5, SPC + 'paintbrush', ('Arcane Arts', 'Тайные искусства'), magic, layout=LAYOUT)
save('cl_quests_content.json')
print('ok')
