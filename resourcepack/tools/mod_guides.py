# Chapters for mods and mod links the quest book did not cover (audit 2026-11-08: mod jars vs chapter ids/texts vs the wiki):
#   tools_tricks    (Tutorials)   - Just Hammers, OnlyExcavators, TreeChop, Vein Mining + Ore Harvester, Right Click Harvest,
#                                   Carry On, Reacharound, inventory helpers, Immersive Lanterns, Combat Roll/Leap, Trade Cycling,
#                                   Lootr, Better Than Mending, Alloy Forgery (forge structure picture from quest_images.py)
#   world_atlas     (Exploration) - structure mods (When Dungeons Arise, YUNG's, villages, The Graveyard, ruins, Sky Villages,
#                                   Simply Houses), Regions Unexplored biomes, Swampier Swamps, Winterly, Creeper Overhaul
#   builders_corner (Crafts)      - Chipped, Stoneworks, Twigs, Handcrafted, Decorative Blocks, Thaumon, Macaw's Holidays,
#                                   Convenient Decor, Winterly decorations
#   mod_links       (Tech)        - Applied Botanics (AE2 x Botania), Create x AE2 recipe alternatives, the oil chain
#                                   (Ad Astra / Create Additions / MI -> Tech Reborn distillation), Almost Unified
# Facts come from the jars and configs (justhammers SizeOption + recipes, onlyexcavatorsconfig.toml + onlyExcavators-balancing
# datapack, treechop-client.toml, veinmining-*.toml, config/serilum/oreharvester.json, rightclickharvest.json5,
# carryon-common.json, combatroll/server.json5, combat_leap, graveyard config + structure nbt (staff fragments in ruins,
# altar in lich_prison), swampier_swamps.json5, winterly.json, create_applied_energistics_recipes_alts and alms_oil_compat
# datapacks). Structures were cross-checked against a scan of the player's world (all groups below had generated).
# Writes config/paxi/datapacks/Prominence_atlas_tags.zip (structure and biome tags used by the atlas).
# usage (from minecraft/): python -X utf8 ru_translation_tools/mod_guides.py, then quests.py and build.py.
import zipfile
from quest_lib import *

TUTORIALS = '5EA21B61C2E147CB'
EXPLORATION = '3E586F2160161EEA'
TECH = '49D52BD6447C5CC0'
CRAFTS = '170A3A84B9870F64'
GOT = ('Got it', 'Понятно')
JH = 'justhammers:'
AF = 'alloy_forgery:'
AF_MATS = ('bricks', 'stone_bricks', 'deepslate_bricks', 'polished_blackstone', 'prismarine_bricks', 'end_stone_bricks')
FORGE_IMG = '{image:prominence_quests:textures/quests/alloy_forge.png width:180 height:137 align:center}'  # quest_images.py
OE = 'onlyexcavators:'


def structure(tag, en, ru):
    return {'type': 'structure', 'structure': tag, 'title': t(en, ru)}


def biome(b, en, ru):
    return {'type': 'biome', 'biome': b, 'title': t(en, ru)}


# ---------------------------------------------------------------- tools & tricks
tools = [
    Q('tt.start', [check(*GOT)], [50], icon=JH + 'iron_hammer', shape='hexagon',
      title=('&e&lTools & Tricks', '&e&lИнструменты и приёмы'), subtitle=('&7Small mods that save hours', '&7Мелкие моды, которые экономят часы'),
      desc=[('&7This pack hides a lot of quality-of-life mods that no tooltip explains: area tools, tree felling, vein mining, carrying chests, quick harvesting and more. Each node here is one of them.',
             '&7В сборке много удобных модов, о которых не рассказывает ни одна подсказка: инструменты по площади, валка деревьев, добыча жил, переноска сундуков, быстрый сбор урожая и другое. Каждый узел этой главы — один из них.')]),
    Q('tt.hammer', [anyof(*[JH + m + '_hammer' for m in ('stone', 'iron', 'gold', 'diamond', 'netherite')])], [100],
      icon=JH + 'iron_hammer', deps=['tt.start'], title=('&6Hammers', '&6Молоты'), subtitle=('&7Just Hammers', '&7Just Hammers'),
      desc=[('&7A hammer mines a &e3x3&7 area of anything a pickaxe can mine. Crafted like a pickaxe with a wider head: stone, iron, gold, diamond, netherite.',
             '&7Молот добывает область &e3x3&7 — всё, что берёт кирка. Крафтится как кирка с широким бойком: каменный, железный, золотой, алмазный, незеритовый.'),
            ('&7Sneak to mine a single block. Each extra block costs durability, and a hammer here &enever breaks&7: near zero it warns you and stops - repair it in time.',
             '&7Присядьте, чтобы добыть один блок. Каждый лишний блок тратит прочность, а молот здесь &eне ломается&7: у нуля он предупреждает и перестаёт работать — вовремя чините.')]),
    Q('tt.cores', [item(JH + 'impact_core')], [200], icon=JH + 'impact_core', deps=['tt.hammer'],
      title=('&6Hammer Cores', '&6Ядра молотов'), subtitle=('&7Bigger areas', '&7Больше площадь'),
      desc=[('&7Cores upgrade hammers. The chain starts from a &enetherite hammer&7: Impact Core -> Reinforced Core -> Reinforced Impact Core -> Destruction Core. A core goes in the middle of the hammer head between two metal blocks.',
             '&7Ядра улучшают молоты. Цепочка начинается с &eнезеритового молота&7: ударное ядро -> укреплённое -> укреплённое ударное -> ядро разрушения. Ядро ставится в середину бойка между двумя блоками металла.'),
            ('&7Impact: &e5x5&7. Reinforced: &e3x3x3&7. Reinforced Impact: &e5x5x3&7. Destructor: &e5x5x5&7.',
             '&7Ударный: &e5x5&7. Укреплённый: &e3x3x3&7. Укреплённый ударный: &e5x5x3&7. Разрушитель: &e5x5x5&7.')]),
    Q('tt.excavator', [anyof(*[OE + m + '_excavator' for m in ('wooden', 'stone', 'iron', 'gold', 'lapis', 'redstone', 'diamond', 'emerald', 'obsidian', 'netherite')])], [100],
      icon=OE + 'iron_excavator', deps=['tt.start'], title=('&6Excavators', '&6Экскаваторы'), subtitle=('&7A hammer for dirt and sand', '&7Молот для земли и песка'),
      desc=[('&7The shovel version of a hammer: digs dirt, sand, gravel and snow by area. Wooden to redstone: &e3x3&7. Gold and obsidian: &e5x5&7. Diamond and emerald: &e7x7&7. Netherite: &e9x9&7.',
             '&7Лопата-версия молота: копает землю, песок, гравий и снег площадью. От деревянного до редстоунового — &e3x3&7, золотой и обсидиановый — &e5x5&7, алмазный и изумрудный — &e7x7&7, незеритовый — &e9x9&7.'),
            ('&7Recipes in this pack are pricier than the mod\'s own (diamonds and metal blocks) - check EMI.',
             '&7Рецепты в сборке дороже, чем в самом моде (алмазы и блоки металла), — смотрите EMI.')]),
    Q('tt.treechop', [check(*GOT)], [75], icon='minecraft:oak_log', deps=['tt.start'],
      title=('&aTree Felling', '&aВалка деревьев'), subtitle=('&7TreeChop', '&7TreeChop'),
      desc=[('&7Trees are &echopped&7, not broken: every hit at the trunk takes a notch out of the log. When the trunk is chopped through, the whole tree falls and drops its logs.',
             '&7Деревья здесь &eрубят&7, а не ломают: каждый удар по стволу делает в бревне зарубку. Когда ствол перерублен, падает всё дерево и роняет брёвна.'),
            ('&7Only real trees (with leaves) fall - your log walls are safe. &eSneak&7 to break a log the normal way.',
             '&7Падают только настоящие деревья (с листвой) — стены из брёвен в безопасности. &eПрисядьте&7, чтобы сломать бревно по-обычному.')]),
    Q('tt.veins', [check(*GOT)], [100], icon='minecraft:iron_ore', deps=['tt.start'], shape='pentagon',
      title=('&bWhole Veins', '&bЖила целиком'), subtitle=('&7Ore Harvester and Vein Mining', '&7Ore Harvester и «Жилокоп»'),
      desc=[('&eSneak&7 and mine an ore with a pickaxe: &eOre Harvester&7 takes the whole vein at once (up to 1000 blocks) and drops everything where you hit. Each extra ore makes the swing a bit longer and costs only a little durability.',
             '&eПрисядьте&7 и добудьте руду киркой: &eOre Harvester&7 заберёт всю жилу сразу (до 1000 блоков) и выбросит добычу в точке удара. Каждый лишний блок чуть удлиняет удар и тратит совсем немного прочности.'),
            ('&7The &bVein Mining&7 enchantment (pickaxe, axe, shovel, hoe) works while &estanding&7: up to 50 ores or logs in one go, and it stops before your tool would break.',
             '&7Чары &b«Жилокоп»&7 (кирка, топор, лопата, мотыга) работают, когда вы &eстоите&7: до 50 блоков руды или брёвен за раз, и инструмент они не доломают.')]),
    Q('tt.harvest', [check(*GOT)], [75], icon='minecraft:wheat', deps=['tt.start'],
      title=('&aQuick Harvest', '&aБыстрый сбор урожая'), subtitle=('&7Right Click Harvest', '&7Right Click Harvest'),
      desc=[('&eRight-click&7 a ripe crop: it is harvested and replanted in one go, and you get a little experience. Holding a &ehoe&7 harvests the crops around it too.',
             '&eПКМ&7 по спелому растению — урожай собран и сразу пересажен, а вы получаете немного опыта. С &eмотыгой&7 в руке собираются и соседние грядки.')]),
    Q('tt.carry', [check(*GOT)], [75], icon='minecraft:chest', deps=['tt.start'],
      title=('&6Carry It', '&6Унести с собой'), subtitle=('&7Carry On', '&7Carry On'),
      desc=[('&eSneak + right-click with both hands empty&7 to pick up a chest with everything inside, or a small animal. Right-click to put it down. Heavy loads slow you.',
             '&eПрисядьте и нажмите ПКМ пустыми руками&7 — поднимете сундук со всем содержимым или небольшое животное. ПКМ — поставить. С тяжёлой ношей вы идёте медленнее.')]),
    Q('tt.place', [check(*GOT)], [50], icon='minecraft:cobblestone', deps=['tt.start'],
      title=('Building Helpers', 'Помощь при стройке'),
      desc=[('&eReacharound&7: look at the edge of the block under you - an outline appears, and you can place a block in front of or beside it without leaning over the edge. Bridges are easy.',
             '&eReacharound&7: посмотрите на край блока под ногами — появится рамка, и блок можно поставить перед ним или сбоку, не подходя к краю. Мосты строятся легко.'),
            ('&eDouble Doors&7: paired doors, trapdoors and gates open together.', '&eDouble Doors&7: парные двери, люки и калитки открываются вместе.')]),
    Q('tt.inventory', [check(*GOT)], [50], icon='minecraft:crafting_table', deps=['tt.start'],
      title=('Inventory Helpers', 'Помощь с инвентарём'),
      desc=[('&eTrash Slot&7: &eT&7 shows the trash slot, &eDelete&7 deletes the hovered stack. &eCrafting Tweaks&7: buttons beside the crafting grid rotate, spread and clear it; &eTab&7 refills the last recipe, &eK&7 compresses a stack.',
             '&eTrash Slot&7: &eT&7 — показать слот-мусорку, &eDelete&7 — удалить стопку под курсором. &eCrafting Tweaks&7: кнопки у сетки крафта поворачивают, распределяют и очищают её; &eTab&7 повторяет последний рецепт, &eK&7 — сжать стопку.'),
            ('&ePolymorph&7: when one recipe can make several items, a button next to the result lets you pick which. &eStack Refill&7: a stack in your hand is refilled from the inventory when it runs out.',
             '&ePolymorph&7: если один рецепт даёт разные предметы, кнопка рядом с результатом позволяет выбрать нужный. &eStack Refill&7: закончившаяся стопка в руке пополняется из инвентаря.')]),
    Q('tt.lantern', [anyof('minecraft:lantern', 'minecraft:soul_lantern')], [75], icon='minecraft:lantern', deps=['tt.start'],
      title=('&eLantern on the Belt', '&eФонарь на поясе'), subtitle=('&7Immersive Lanterns', '&7Immersive Lanterns'),
      desc=[('&7Put a lantern into its &eaccessory slot&7 (&eH&7 opens accessories): it hangs on your belt, swings as you walk and lights the way - both hands stay free.',
             '&7Положите фонарь в &eслот аксессуаров&7 (&eH&7 открывает аксессуары): он повиснет на поясе, будет качаться при ходьбе и освещать путь — обе руки свободны.'),
            ('&7The light comes from &eLambDynamicLights&7: torches, lanterns and glowing items in your hands light the area too.',
             '&7Свет даёт &eLambDynamicLights&7: факелы, фонари и светящиеся предметы в руках тоже освещают всё вокруг.')]),
    Q('tt.roll', [check(*GOT)], [75], icon='minecraft:leather_boots', deps=['tt.start'],
      title=('&cRoll and Leap', '&cКувырок и рывок'), subtitle=('&7Combat Roll, Combat Leap', '&7Combat Roll, Combat Leap'),
      desc=[('&eLeft Alt&7 rolls: a short dash with a moment of invulnerability. It needs 6 food points and recharges for 6 seconds. Enchantments: &eLongfooted&7 (longer roll), &eAcrobat&7 (faster recharge), &eMulti-Roll&7 (extra rolls).',
             '&eЛевый Alt&7 — кувырок: короткий рывок с мгновением неуязвимости. Нужно 6 единиц сытости, перезарядка 6 секунд. Чары: &e«Длинный шаг»&7 (дальше), &e«Акробат»&7 (быстрее перезарядка), &e«Повторные кувырки»&7 (больше кувырков).'),
            ('&7Swings of Better Combat weapons push you a little forward - heavy weapons further.',
             '&7Удары оружием Better Combat немного толкают вас вперёд — тяжёлым оружием дальше.')]),
    Q('tt.trades', [check(*GOT)], [50], icon='minecraft:emerald', deps=['tt.start'],
      title=('Villager Trades', 'Торговля с жителями'), subtitle=('&7Trade Cycling', '&7Trade Cycling'),
      desc=[('&7Until you trade with a villager, the button in its trade screen rerolls its offers. Look for the enchanted book you need without breaking lecterns.',
             '&7Пока вы не торговали с жителем, кнопка в окне торговли перебрасывает его предложения. Ищите нужную книгу, не ломая кафедры.')]),
    Q('tt.loot', [check(*GOT)], [50], icon='minecraft:chest_minecart', deps=['tt.start'],
      title=('Loot for Everyone', 'Добыча для каждого'), subtitle=('&7Lootr', '&7Lootr'),
      desc=[('&7Chests in structures are &eLootr&7 chests: every player gets their own loot from each one, so a friend who came first takes nothing from you.',
             '&7Сундуки в структурах — это сундуки &eLootr&7: каждый игрок получает из них свою добычу, так что пришедший первым друг ничего у вас не заберёт.')]),
    Q('tt.mending', [check(*GOT)], [50], icon='minecraft:experience_bottle', deps=['tt.start'],
      title=('Repair with Experience', 'Починка опытом'), subtitle=('&7Better Than Mending', '&7Better Than Mending'),
      desc=[('&eSneak + right-click&7 with a damaged &eMending&7 item in hand: it is repaired with your experience levels.',
             '&eПрисядьте и нажмите ПКМ&7 с повреждённым предметом с &e«Починкой»&7 в руке — он чинится за ваш опыт.')]),
    # Alloy Forgery: structure from ForgeControllerBlockEntity (floor 3x3 at y-1, centre may be a hopper; a plus of 4 around
    # the centre column on the controller layer and the one above), tiers and tanks from data/alloy_forgery/alloy_forges
    # (default tank 48000), recipes from the jar plus the alms_recipe_additions datapack and our Prominence_alloy_ores
    # (prominence_patches/alloy_ores.py: gem/dust ores and the metals the blasting adapter gave 1 ingot for)
    Q('tt.forge', [anyof(*[AF + m + '_forge_controller' for m in AF_MATS])], [150],
      icon=AF + 'stone_bricks_forge_controller', deps=['tt.start'], shape='pentagon',
      title=('&6Alloy Forge', '&6Сплавочная печь'), subtitle=('&7Alloy Forgery', '&7Alloy Forgery'),
      desc=[('&7The &eAlloy Forge&7 is a multiblock furnace: it smelts ore with a bonus (2 raw iron give 3 ingots, ore mined with Silk Touch gives 2) and mixes alloys - bronze, steel, electrum, invar, brass. Every recipe is in EMI.',
             '&7&eСплавочная печь&7 — многоблочная плавильня: плавит руду с прибавкой (2 рудного железа дают 3 слитка, руда, добытая с «Шёлковым касанием», — 2) и смешивает сплавы — бронзу, сталь, электрум, инвар, латунь. Все рецепты есть в EMI.'),
            ('&7Fuel goes into the controller: a lava bucket lasts longest, then a block of coal, a blaze rod, coal or charcoal.',
             '&7Топливо кладётся в контроллер: дольше всего горит ведро лавы, затем угольный блок, огненный стержень, уголь или древесный уголь.'),
            PB,
            (FORGE_IMG, FORGE_IMG),
            ('&7Build it from &e16 blocks&7 of one material plus the controller:\n'
             '&7- &efloor&7: a full 3x3 square;\n'
             '&7- &etwo layers above&7: 4 blocks in a plus around an empty centre, the corners stay empty;\n'
             '&7- the &econtroller&7 takes the front place of the lower plus, facing you.',
             '&7Её строят из &e16 блоков&7 одного материала и контроллера:\n'
             '&7- &eпол&7 — сплошной квадрат 3x3;\n'
             '&7- &eдва слоя выше&7 — по 4 блока крестом вокруг пустого центра, углы пустые;\n'
             '&7- &eконтроллер&7 встаёт на переднее место нижнего креста, лицом к вам.'),
            ('&7On the right of the picture are the layers seen from above, the top one first. A &ehopper&7 may take the middle of the floor. If the shape is wrong, the controller says &cInvalid Multiblock Configuration&7.',
             '&7Справа на картинке — слои сверху, начиная с верхнего. В центр пола можно поставить &eворонку&7. Если форма неверна, контроллер пишет &cInvalid Multiblock Configuration&7.')]),
    Q('tt.forge_tiers', [anyof(*[AF + m + '_forge_controller' for m in ('polished_blackstone', 'prismarine_bricks', 'end_stone_bricks')])], [200],
      icon=AF + 'end_stone_bricks_forge_controller', deps=['tt.forge'],
      title=('&6Forge Tiers', '&6Уровни печи'), subtitle=('&7Alloy Forgery', '&7Alloy Forgery'),
      desc=[('&7The material sets the forge tier, its speed and its fuel tank. Some recipes need a higher tier, and a higher tier gets more ingots out of ore.',
             '&7Материал задаёт уровень печи, её скорость и запас топлива. Некоторым рецептам нужен уровень выше, а печь выше уровнем выжимает из руды больше слитков.'),
            ('&e1&7: bricks, stone bricks.\n'
             '&e1&7, speed x1.5, tank x2: deepslate bricks or tiles, polished deepslate.\n'
             '&e2&7, speed x1.5, tank x2: polished blackstone or its bricks, prismarine bricks.\n'
             '&e3&7, speed x2, tank x4: end stone bricks.',
             '&e1&7: кирпичи, каменные кирпичи.\n'
             '&e1&7, скорость x1,5, бак x2: глубинносланцевые кирпичи или плитка, полированный глубинный сланец.\n'
             '&e2&7, скорость x1,5, бак x2: полированный чернит или его кирпичи, призмариновые кирпичи.\n'
             '&e3&7, скорость x2, бак x4: кирпичи из эндерняка.'),
            ('&7From tier 2, 2 raw iron give 4 ingots and Silk Touch ore gives 3 (4 at tier 3). At tier 3, &e4 gold ingots + 4 netherite scrap&7 give &e2 netherite ingots&7 instead of one.',
             '&7С уровня 2 из 2 рудного железа выходит 4 слитка, из руды с «Шёлковым касанием» — 3 (на уровне 3 — 4). На уровне 3 &e4 золотых слитка + 4 незеритового лома&7 дают &e2 незеритовых слитка&7 вместо одного.'),
            ('&7In this pack a tier 3 forge also melts Advanced Netherite tools and armor back into their ingots, and any forge turns a raw desh, ostrum or calorite block from Ad Astra into 2 metal blocks (3 from tier 2).',
             '&7В этой сборке печь уровня 3 ещё переплавляет инструменты и броню Advanced Netherite обратно в их слитки, а любая печь превращает блок рудного деша, острума или калорита из Ad Astra в 2 блока металла (с уровня 2 — в 3).'),
            # Prominence_alloy_ores datapack (prominence_patches/alloy_ores.py), all from tier 1
            ('&7Silk Touch ore from the other mods goes in too, from tier 1. Gem ores give their gems by tier: diamond, emerald and quartz 1/2/2, lapis 7/10/13, redstone 5/7/9. Ore of desh, ostrum, calorite, etyr, thallasium and necoium gives 2/3/4 ingots, like iron. The gem and dust ores of Tech Reborn, Mythic Upgrades, BetterNether, BetterEnd, Powah, Things and Soulslike Weaponry and Modern Industrialization salt have recipes as well.',
             '&7Руду других модов, добытую с «Шёлковым касанием», печь тоже берёт, с уровня 1. Самоцветные руды дают камни по уровням: алмаз, изумруд и кварц — 1/2/2, лазурит — 7/10/13, редстоун — 5/7/9. Руда деша, острума, калорита, этира, талласия и некоия даёт 2/3/4 слитка, как железо. Рецепты есть и для самоцветных и пылевых руд Tech Reborn, Mythic Upgrades, BetterNether, BetterEnd, Powah, Things и Soulslike Weaponry, и для соли Modern Industrialization.')]),
]

# ---------------------------------------------------------------- world atlas
atlas = [
    Q('wa.start', [check(*GOT)], [50], icon='minecraft:filled_map', shape='hexagon',
      title=('&b&lWorld Atlas', '&b&lАтлас мира'), subtitle=('&7What the world hides', '&7Что прячет мир'),
      desc=[('&7Dozens of mods add places to find: dungeons, villages, ruins, graveyards, new biomes and the creatures in them. This chapter is a travel list - the Explorer\'s Compass finds any of them.',
             '&7Десятки модов добавляют места, которые стоит найти: подземелья, деревни, руины, кладбища, новые биомы и их обитателей. Эта глава — список путешественника; компас исследователя найдёт любое из них.')]),
    Q('wa.wda', [structure('#prominence_atlas:dungeons_arise', 'Enter a When Dungeons Arise structure', 'Войти в структуру When Dungeons Arise')], [250],
      icon='minecraft:mossy_stone_bricks', deps=['wa.start'], shape='pentagon', title=('&cWhen Dungeons Arise', '&cWhen Dungeons Arise'),
      desc=[('&7Huge hand-built dungeons: monasteries, foundries, mines, a plague asylum, pirate ships, bandit towns, illager forts. Many floors, many enemies and some of the best loot outside the bosses.',
             '&7Огромные подземелья ручной работы: монастыри, литейные, шахты, чумная лечебница, пиратские корабли, бандитские городки, крепости иллагеров. Много этажей, много врагов и одна из лучших добыч вне боссов.')]),
    Q('wa.yung', [structure('#prominence_atlas:yungs', "Enter one of YUNG's structures", "Войти в структуру YUNG's")], [150],
      icon='minecraft:cobweb', deps=['wa.start'], title=("&6YUNG's Reworks", "&6Переделки YUNG's"),
      desc=[("&7YUNG's mods rebuild vanilla places: dungeons with themed rooms, mineshafts in a dozen biome styles, deeper desert and jungle temples, witch huts and ocean monuments.",
             "&7Моды YUNG's перестраивают знакомые места: подземелья с тематическими комнатами, шахты в десятке биомных стилей, глубокие пустынные и джунглевые храмы, хижины ведьм и океанские монументы.")]),
    Q('wa.villages', [structure('#prominence_atlas:villages', 'Visit a reworked village', 'Посетить новую деревню')], [100],
      icon='minecraft:bell', deps=['wa.start'], title=('&aVillages', '&aДеревни'),
      desc=[("&7Villages here come from ChoiceTheorem's, Towns & Towers and Integrated Villages: fortified, biome-styled, pirate, airship, clockwork and tavern villages.",
             "&7Деревни здесь от ChoiceTheorem's, Towns & Towers и Integrated Villages: укреплённые, в стиле биома, пиратские, деревни-дирижабли, механические и деревни с тавернами.")]),
    Q('wa.sky', [structure('skyvillages:skyvillage', 'Find a sky village', 'Найти небесную деревню')], [200],
      icon='minecraft:white_wool', deps=['wa.villages'], title=('&bSky Village', '&bНебесная деревня'),
      desc=[('&7Some villagers live in the clouds, on floating islands with their own traders. Look up.', '&7Некоторые жители живут в облаках, на парящих островах со своими торговцами. Посмотрите вверх.')]),
    Q('wa.houses', [structure('#prominence_atlas:houses', 'Find a lone house', 'Найти одинокий дом')], [75],
      icon='minecraft:oak_door', deps=['wa.villages'], title=('Lone Houses', 'Одинокие дома'), subtitle=('&7Simply Houses', '&7Simply Houses'),
      desc=[('&7Forts, chapels, inns, forges and woodcutter huts stand alone in forests, plains and taigas. A good roof for a first night.',
             '&7Форты, часовни, трактиры, кузницы и хижины лесорубов стоят поодиночке в лесах, равнинах и тайге. Хорошая крыша для первой ночи.')]),
    Q('wa.ruins', [structure('#prominence_atlas:ruins', 'Explore a ruin', 'Исследовать руины')], [100],
      icon='minecraft:cracked_stone_bricks', deps=['wa.start'], title=('&7Ruins and Shrines', '&7Руины и святилища'),
      desc=[("&7Philip's Ruins, Explorify and Explorations scatter ruins, crypts, towers, shrines, wells, campsites and supply caches. Small, quick and often with a chest.",
             "&7Philip's Ruins, Explorify и Explorations разбрасывают по миру руины, склепы, башни, святилища, колодцы, лагеря и тайники. Небольшие, быстрые и часто с сундуком.")]),
    Q('wa.graveyard', [structure('#prominence_atlas:graveyard', 'Find a graveyard', 'Найти кладбище')], [100],
      icon='minecraft:skeleton_skull', deps=['wa.start'], title=('&8The Graveyard', '&8Кладбища'),
      desc=[('&7Graves, crypts, haunted houses and great graveyards. At night the undead of The Graveyard rise around them: ghouls, revenants in packs, reapers.',
             '&7Могилы, склепы, дома с привидениями и большие кладбища. Ночью вокруг них поднимается нежить The Graveyard: гули, стаи выходцев, жнецы душ.')]),
    Q('wa.gy_mobs', [kill('graveyard:ghoul', 'Kill a Ghoul', 'Убить гуля'), kill('graveyard:revenant', 'Kill a Revenant', 'Убить выходца')], [150],
      icon='minecraft:rotten_flesh', deps=['wa.graveyard'], title=('&8Night Shift', '&8Ночная смена'),
      desc=[('&7They burn in daylight, so hunt at night - and bring friends or a good weapon: revenants come five to eight at a time.',
             '&7Днём они горят, так что охотьтесь ночью — и берите друзей или хорошее оружие: выходцы приходят по пять-восемь.')]),
    Q('wa.staff', [item('graveyard:lower_bone_staff'), item('graveyard:middle_bone_staff'), item('graveyard:upper_bone_staff')], [300],
      icon='graveyard:middle_bone_staff', deps=['wa.graveyard'], title=('&5Ominous Staff', '&5Зловещий посох'),
      desc=[('&7Three &5Ominous Bone Staff Fragments&7 lie in sunken graveyard &eruins&7 in deep and frozen oceans. Collect all three.',
             '&7Три &5обломка зловещего костяного посоха&7 лежат в затонувших кладбищенских &eруинах&7 в глубоких и ледяных океанах. Соберите все три.')]),
    Q('wa.prison', [structure('graveyard:lich_prison', 'Find the Lich Prison', 'Найти Тюрьму лича')], [200],
      icon='graveyard:altar', deps=['wa.staff'], title=('&5The Prison', '&5Тюрьма'),
      desc=[('&7Somewhere in a forest stands the prison of a fallen champion, with an &eAltar&7 at its heart. The staff fragments belong there.',
             '&7Где-то в лесу стоит тюрьма павшего чемпиона, а в её сердце — &eалтарь&7. Обломкам посоха место там.')]),
    Q('wa.champion', [kill('graveyard:lich', 'Defeat the Corrupted Champion', 'Победить Испорченного чемпиона')], [800],
      icon='minecraft:wither_skeleton_skull', deps=['wa.prison'], shape='gear', size=1.5, title=('&4Corrupted Champion', '&4Испорченный чемпион'),
      desc=[('&7Place the three fragments on the Altar - lower, middle, upper - and the champion breaks free. It fights in phases: it heals and casts spells, rains corpses and lifts you into the air, then hunts you down in its final form.',
             '&7Поставьте три обломка на алтарь — нижний, средний, верхний — и чемпион вырвется на свободу. Бой идёт фазами: он лечится и колдует, обрушивает дождь из трупов и поднимает вас в воздух, а в последней форме преследует вас.'),
            ('&7Some 600 base health over its phases and heavy armor. Bring a healer or many potions.', '&7Около 600 базового здоровья на все фазы и тяжёлая броня. Возьмите лекаря или много зелий.')]),
    Q('wa.regions', [biome('#prominence_atlas:regions_unexplored', 'Visit a Regions Unexplored biome', 'Посетить биом Regions Unexplored')], [75],
      icon='minecraft:cherry_sapling', deps=['wa.start'], title=('&aRegions Unexplored', '&aНеизведанные земли'),
      desc=[('&7Dozens of new biomes: maple and magnolia forests, pine slopes, clover plains, willow forests, towering cliffs, ancient deltas. Most bring their own wood.',
             '&7Десятки новых биомов: кленовые и магнолиевые леса, сосновые склоны, клеверные равнины, ивовые леса, высокие утёсы, древние дельты. У многих своя древесина.')]),
    Q('wa.caves', [biome('#prominence_atlas:regions_caves', 'Find a special cave biome', 'Найти особую пещеру')], [150],
      icon='minecraft:redstone', deps=['wa.regions'], title=('&cStrange Caves', '&cСтранные пещеры'),
      desc=[('&7Underground there are &ebioshroom caves&7 with glowing mushrooms, &credstone caves&7, scorching caves and the crystal &dprismachasm&7.',
             '&7Под землёй есть &eгрибные пещеры&7 со светящимися грибами, &cредстоунские пещеры&7, жгучие пещеры и кристальный &dпризматический хаос&7.')]),
    Q('wa.swamp', [biome('#prominence_atlas:swamps', 'Visit a swamp', 'Посетить болото')], [75],
      icon='swampier_swamps:cattail', deps=['wa.regions'], title=('&2Swampier Swamps', '&2Болота'),
      desc=[('&7Swamps grew cattails, big lily pads, mud puddles, dragonflies and &eswamp gas&7. A gas cloud poisons whoever walks through it and &cexplodes from fire&7.',
             '&7В болотах выросли рогоз, большие кувшинки, грязевые лужи, стрекозы и &eболотный газ&7. Облако газа отравляет проходящих и &cвзрывается от огня&7.'),
            ('&7Catch the gas with a &eglass bottle&7: a Swamp Gas Bottle is strong furnace fuel and makes a Gas Lamp.',
             '&7Наберите газ в &eстеклянную бутылку&7: бутылка болотного газа — сильное топливо для печи и основа газовой лампы.')]),
    Q('wa.winter', [biome('#prominence_atlas:snowy', 'Visit a snowy biome', 'Посетить снежный биом')], [75],
      icon='winterly:icicle', deps=['wa.regions'], title=('&bWinterly', '&bЗима'),
      desc=[('&7Cold lands got frozen grass and flowers, icicles in caves and &bcryomarble&7 - a cold mineral that makes tools. Gift boxes, garlands and scarves come from the same mod.',
             '&7В холодных краях появились замёрзшие трава и цветы, сосульки в пещерах и &bкриомрамор&7 — холодный минерал для инструментов. Подарочные коробки, гирлянды и шарфы — из того же мода.')]),
    # wa.creepers removed 2026-11-21: Creeper Overhaul left the pack in 4.1.9
]

# ---------------------------------------------------------------- builder's corner
CH = 'chipped:'
builders = [
    Q('bc.start', [check(*GOT)], [50], icon='handcrafted:oak_chair', shape='hexagon',
      title=("&6&lBuilder's Corner", '&6&lУголок строителя'), subtitle=('&7Thousands of blocks, where to start', '&7Тысячи блоков: с чего начать'),
      desc=[('&7The decoration mods of this pack add several thousand blocks. This chapter shows where they come from - search a mod name in EMI with &e@modname&7.',
             '&7Декоративные моды сборки добавляют несколько тысяч блоков. Эта глава подскажет, откуда они берутся; в EMI ищите по моду через &e@имямода&7.')]),
    Q('bc.chipped', [anyof(*[CH + b for b in ('botanist_workbench', 'glassblower', 'carpenters_table', 'loom_table', 'mason_table', 'alchemy_bench', 'tinkering_table')])], [100],
      icon=CH + 'mason_table', deps=['bc.start'], shape='pentagon', title=('&6Chipped', '&6Chipped'), subtitle=('&7Seven workbenches', '&7Семь верстаков'),
      desc=[('&7Chipped re-cuts ordinary blocks into dozens of variants each, for free. Every workbench takes its own family: wood, stone, glass, wool, plants, metal and odds and ends.',
             '&7Chipped бесплатно перерезает обычные блоки в десятки вариантов каждый. У каждого верстака своё семейство: дерево, камень, стекло, шерсть, растения, металл и разное.'),
            ('&7Put a stack in and pick the look. In EMI, &eU&7 on a block shows which bench takes it.',
             '&7Положите стопку и выберите вид. В EMI клавиша &eU&7 на блоке покажет, какой верстак его берёт.')]),
    Q('bc.stoneworks', [item('stoneworks:granite_pavers')], [50], icon='stoneworks:granite_pavers', deps=['bc.start'],
      title=('Stoneworks', 'Каменные работы'),
      desc=[('&7Pavers, tiles, plates, shingles and cobbled versions of every vanilla stone - all from the &estonecutter&7, together with slabs, stairs and walls.',
             '&7Брусчатка, плитка, пластины, черепица и булыжные версии каждого обычного камня — всё на &eкамнерезе&7, вместе с плитами, ступенями и стенами.')]),
    Q('bc.twigs', [anyof('twigs:twig', 'twigs:pebble')], [50], icon='twigs:twig', deps=['bc.start'], title=('Twigs', 'Веточки'),
      desc=[('&7Twigs and pebbles lie on the ground and can be placed back as decoration. The mod also adds lamps, paper lanterns, tables, bamboo mats and new stones: &eschist&7, &erhyolite&7, &ebloodstone&7 and silt.',
             '&7Веточки и камешки лежат на земле, их можно ставить обратно как украшение. Ещё мод добавляет лампы, бумажные фонари, столы, бамбуковые циновки и новые камни: &eсланец&7, &eриолит&7, &eгелиотроп&7 и ил.')]),
    Q('bc.handcrafted', [item('handcrafted:oak_chair')], [75], icon='handcrafted:oak_chair', deps=['bc.start'], title=('Handcrafted', 'Мебель'),
      desc=[('&7Chairs, benches, couches, tables, desks, shelves, cupboards, counters and fancy beds in every wood. You can &esit&7 on chairs and couches.',
             '&7Стулья, скамьи, диваны, столы, письменные столы, полки, шкафы, кухонные тумбы и изысканные кровати из любого дерева. На стулья и диваны можно &eсесть&7.'),
            ('&7Right-click a chair with a &ecushion&7 or a table with a &esheet&7 to dress it up.', '&7ПКМ &eподушкой&7 по стулу или &eпростынёй&7 по столу — и мебель преобразится.')]),
    Q('bc.decorative', [anyof('decorative_blocks:chandelier', 'decorative_blocks:brazier', 'decorative_blocks:oak_beam')], [50], icon='decorative_blocks:chandelier',
      deps=['bc.start'], title=('Decorative Blocks', 'Декоративные блоки'),
      desc=[('&7Beams, palisades, seats, lattices, big chains, chandeliers and braziers - the details that make a medieval build.',
             '&7Балки, частоколы, сиденья, решётки, большие цепи, канделябры и очаги — детали, из которых складывается средневековая постройка.')]),
    Q('bc.thaumon', [anyof('thaumon:greatwood_log', 'thaumon:silverwood_log', 'thaumon:eldritch_stone')], [75], icon='thaumon:greatwood_log', deps=['bc.start'],
      title=('&5Thaumon', '&5Thaumon'),
      desc=[('&7Arcane-style blocks: greatwood and silverwood, ancient and eldritch stone, grimoires and alchemist bookshelves. &eMutagen&7 turns an oak log into greatwood, a birch log into silverwood and obsidian into eldritch stone.',
             '&7Блоки в магическом стиле: великое и серебряное дерево, древний и потусторонний камень, гримуары и книжные полки алхимика. &eМутаген&7 превращает дубовое бревно в великое дерево, берёзовое — в серебряное, обсидиан — в потусторонний камень.')]),
    Q('bc.holidays', [check(*GOT)], [50], icon='minecraft:jack_o_lantern', deps=['bc.start'], title=("Macaw's Holidays", 'Праздники'),
      desc=[('&7Halloween and winter decorations: gravestones, spooky cobwebs, friendly pumpkins, witch cauldrons, bats and cats on the walls, snowy pines.',
             '&7Украшения к Хэллоуину и зиме: надгробия, жуткая паутина, добрые тыквы, ведьмины котлы, летучие мыши и кошки на стенах, заснеженные сосны.')]),
    Q('bc.convenient', [anyof('convenientdecor:cyan_umbrella', 'convenientdecor:blue_raincoat')], [50], icon='convenientdecor:cyan_umbrella', deps=['bc.start'],
      title=('Convenient Decor', 'Мелочи для уюта'),
      desc=[('&7Leaf piles, umbrellas, raincoats, rain boots and hats - and beach toys. Some of it you can wear.',
             '&7Кучки листьев, зонты, дождевики, резиновые сапоги и шляпы — и пляжные игрушки. Кое-что можно надеть.')]),
    Q('bc.winterly', [anyof('winterly:red_gift_box', 'winterly:garland_lights')], [50], icon='winterly:red_gift_box', deps=['bc.start'],
      title=('Winter Decorations', 'Зимние украшения'),
      desc=[('&7Garland lights, snow bricks, icicle blocks and panes, candy canes. A &egift box&7 holds a few items: place it, right-click to put items in, take it with Silk Touch.',
             '&7Гирлянды, снежные кирпичи, ледяные блоки и стёкла, леденцы. &eПодарочная коробка&7 вмещает несколько предметов: поставьте её, ПКМ — положить предметы, забрать — шёлковым касанием.')]),
]

# ---------------------------------------------------------------- mod links
links = [
    Q('ml.start', [check(*GOT)], [50], icon='appbot:fluix_mana_pool', shape='hexagon',
      title=('&d&lMod Links', '&d&lСвязки модов'), subtitle=('&7Where mods meet', '&7Где моды встречаются'),
      desc=[('&7Some mods here are wired into each other: AE2 stores Botania mana, Create parts replace AE2 materials, and oil from three mods ends up in one distillation tower.',
             '&7Некоторые моды здесь связаны друг с другом: AE2 хранит ману Botania, детали Create заменяют материалы AE2, а нефть из трёх модов сходится в одной дистилляционной колонне.')]),
    Q('ml.mana_cell', [item('appbot:mana_storage_cell_1k')], [150], icon='appbot:mana_storage_cell_1k', deps=['ml.start'],
      title=('&dMana in ME', '&dМана в МЭ'), subtitle=('&7Applied Botanics', '&7Applied Botanics'),
      desc=[('&7Mana storage cells keep Botania mana inside an ME network, from 1k to 256k. A portable cell carries mana with you.',
             '&7Ячейки хранения маны держат ману Botania внутри МЭ-сети, от 1k до 256k. Портативная ячейка носит ману с собой.')]),
    Q('ml.pool', [item('appbot:fluix_mana_pool')], [200], icon='appbot:fluix_mana_pool', deps=['ml.mana_cell'],
      title=('&dFluix Mana Pool', '&dФлюисовый бассейн маны'),
      desc=[('&7A mana pool backed by the ME network: mana poured into it goes to the mana cells, and whatever draws from the pool takes from the cells. Runic altars and infusions next to it never run dry.',
             '&7Бассейн маны, за которым стоит МЭ-сеть: налитая в него мана уходит в ячейки, а всё, что берёт ману из бассейна, берёт её из ячеек. Рунические алтари и наполнение рядом с ним не простаивают.')]),
    Q('ml.p2p', [item('appbot:mana_p2p_tunnel')], [150], icon='appbot:mana_p2p_tunnel', deps=['ml.mana_cell'],
      title=('Mana P2P Tunnel', 'Мана P2P тоннель'),
      desc=[('&7Moves mana through the ME network like any other P2P tunnel - no more chains of spreaders across the base.',
             '&7Передаёт ману по МЭ-сети, как любой другой P2P тоннель, — без цепочек распределителей через всю базу.')]),
    Q('ml.quartz', [item('ae2:charged_certus_quartz_crystal')], [100], icon='create:polished_rose_quartz', deps=['ml.start'],
      title=('&bCreate x AE2', '&bCreate x AE2'), subtitle=('&7Quartz from rose quartz', '&7Кварц из розового кварца'),
      desc=[('&7The AE2 &eCharger&7 turns Create\'s &dPolished Rose Quartz&7 into Charged Certus Quartz - no certus farm needed early on.',
             '&7&eЗарядник&7 AE2 превращает &dполированный розовый кварц&7 Create в заряженный истинный кварц — на старте не нужна ферма кварца.')]),
    Q('ml.press', [check(*GOT)], [100], icon='ae2:inscriber', deps=['ml.quartz'], title=('Inscriber Shortcuts', 'Приёмы для вырезателя'),
      desc=[('&7Presses can be copied in the inscriber with a &eBlock of Andesite Alloy&7 instead of an iron block. Fluix Dust can be inscribed from obsidian dust, Certus Quartz Dust from Create New Age\'s Overcharged Diamond.',
             '&7Прессы можно копировать в вырезателе с &eблоком андезитового сплава&7 вместо железного блока. Флюисовую пыль вырезают из обсидиановой, пыль истинного кварца — из заряженного алмаза Create New Age.'),
            ('&7Quartz fixtures and quartz glass also have recipes with Create parts - check EMI.', '&7У кварцевых светильников и кварцевого стекла тоже есть рецепты с деталями Create — смотрите EMI.')]),
    Q('ml.oil', [item('techreborn:distillation_tower')], [250], icon='techreborn:distillation_tower', deps=['ml.start'], shape='pentagon',
      title=('&6One Oil Chain', '&6Единая нефтепереработка'),
      desc=[('&7The Tech Reborn &eDistillation Tower&7 accepts oil from other mods: Ad Astra oil, Create Crafts & Additions seed oil and Modern Industrialization plant oil all become Tech Reborn oil plus MI ethanol.',
             '&7&eДистилляционная колонна&7 Tech Reborn принимает нефть других модов: нефть Ad Astra, семенное масло Create Crafts & Additions и растительное масло Modern Industrialization превращаются в нефть Tech Reborn и этанол MI.'),
            ('&7MI crude oil splits there into sulfuric light fuel, heavy fuel and naphtha. One Ad Astra oil well can feed both tech mods.',
             '&7Сырая нефть MI разделяется там на сернистое лёгкое топливо, тяжёлое топливо и нафту. Одна нефтяная скважина Ad Astra может кормить оба технических мода.')]),
    Q('ml.unify', [check(*GOT)], [50], icon='minecraft:raw_copper', deps=['ml.start'], title=('One Copper, Not Five', 'Одна медь, а не пять'),
      subtitle=('&7Almost Unified', '&7Almost Unified'),
      desc=[('&7When several mods add the same ore, ingot or dust, &eAlmost Unified&7 merges them into one item: every machine accepts it and every recipe gives it. If two ingots still look different, both work.',
             '&7Когда несколько модов добавляют одну и ту же руду, слиток или пыль, &eAlmost Unified&7 сводит их в один предмет: его принимает любая машина и выдаёт любой рецепт. Если два слитка всё же выглядят по-разному, работают оба.'),
            ('&7Energy works the same way - see the Traveler\'s Handbook.', '&7С энергией так же — см. «Справочник путника».')]),
]

chapter('tools_tricks', TUTORIALS, 13, JH + 'iron_hammer', ('&e Tools & Tricks', '&e Инструменты и приёмы'), tools, layout={'r1': 3.2})
chapter('world_atlas', EXPLORATION, 9, 'minecraft:filled_map', ('&b World Atlas', '&b Атлас мира'), atlas, layout={'r1': 3.2})
chapter('builders_corner', CRAFTS, 6, 'handcrafted:oak_chair', ("&6 Builder's Corner", '&6 Уголок строителя'), builders, layout={'r1': 3.2})
chapter('mod_links', TECH, 9, 'appbot:fluix_mana_pool', ('&d Mod Links', '&d Связки модов'), links, layout={'r1': 3.0})
save('cl_quests_guides.json')

# ---------------------------------------------------------------- atlas tags datapack
import glob, re, json  # noqa: E402

structs, biomes = {}, {}
for j in glob.glob('mods/*.jar'):
    try:
        names = zipfile.ZipFile(j).namelist()
    except Exception:
        continue
    for n in names:
        m = re.match(r'data/([^/]+)/worldgen/(structure|biome)/(.+)\.json$', n)
        if m:
            (structs if m.group(2) == 'structure' else biomes).setdefault(m.group(1), set()).add(m.group(3))


def ids(ns, keep=lambda p: True):
    return [ns + ':' + p for p in sorted(structs.get(ns, ())) if keep(p)]


tags = {
    'dungeons_arise': ids('dungeons_arise'),
    'yungs': ids('betterdungeons', lambda p: 'nether' not in p) + ids('bettermineshafts') + ids('betterdeserttemples') + ids('betterjungletemples')
    + ids('betteroceanmonuments') + ids('betterwitchhuts'),
    'villages': ids('ctov') + ids('towns_and_towers', lambda p: 'village' in p) + ids('integrated_villages') + ids('skyvillages'),
    'houses': ids('simply_houses'),
    'ruins': ids('philipsruins', lambda p: not re.search(r'end_|nether|ghast', p)) + ids('explorify', lambda p: p not in ('end_shipwreck', 'black_spiral'))
    + ids('explorations'),
    'graveyard': ids('graveyard', lambda p: p not in ('lich_prison', 'altar')),
}
ru_biomes = sorted(biomes.get('regions_unexplored', ()))
btags = {
    'regions_unexplored': ['regions_unexplored:' + b for b in ru_biomes],
    'regions_caves': ['regions_unexplored:' + b for b in ru_biomes if re.search(r'caves|prismachasm', b)],
    'swamps': ['minecraft:swamp', 'minecraft:mangrove_swamp', '#c:swamp'] + ['regions_unexplored:' + b for b in ru_biomes if 'swamp' in b or 'marsh' in b or 'bayou' in b],
    'snowy': ['minecraft:' + b for b in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'snowy_beach', 'ice_spikes', 'frozen_peaks', 'jagged_peaks', 'grove', 'frozen_river', 'frozen_ocean', 'deep_frozen_ocean')]
    + ['#c:snowy'] + ['regions_unexplored:' + b for b in ru_biomes if re.search(r'frozen|snow|ice|cold|boreal', b)],
}
with zipfile.ZipFile('config/paxi/datapacks/Prominence_atlas_tags.zip', 'w', zipfile.ZIP_DEFLATED) as out:
    out.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence quest atlas: structure and biome tags'}}))
    for name, vals in tags.items():
        assert vals, name
        out.writestr('data/prominence_atlas/tags/worldgen/structure/%s.json' % name,
                     json.dumps({'replace': False, 'values': [{'id': v, 'required': False} for v in vals]}, indent=1))
    for name, vals in btags.items():
        assert vals, name
        out.writestr('data/prominence_atlas/tags/worldgen/biome/%s.json' % name,
                     json.dumps({'replace': False, 'values': [{'id': v, 'required': False} for v in vals]}, indent=1))
print('quests', len(tools), len(atlas), len(builders), len(links), 'strings', len(cl))
print('structure tags', {k: len(v) for k, v in tags.items()}, 'biome tags', {k: len(v) for k, v in btags.items()})
