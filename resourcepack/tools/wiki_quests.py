# Chapters for topics the quest book did not explain, found by comparing the official wiki
# (wiki.cinderstonestudios.com/prominence-hasturian-era, downloaded 2026-11-06) with the quest texts:
#   simple_bows  (weapons group)  - Simply Bows upgrades: Starweave, bow-strings, frames, rune etchings
#   armor_trims  (Tutorials)      - Better Trims effects of every trim material
#   vaaz_notes   (Tutorials)      - energy conversion, moving spawners, unique weapons, seasonal events
# Facts: simplybows-0.1.4 lang + config/simplybows/config.toml ([loot], [upgrades]) + its AnvilScreenHandlerMixin
# (bow in the left slot, component in the right); config/bettertrims.json (enabled effects and their values;
# dragon's breath, amethyst and glowstone are disabled in this pack); wiki pages trimming, energy-conversion,
# spawner-move, unique-weapons, seasonal-events.
# No spoilers on purpose: boss names, where the Contained Remnant transforms and what rune etchings do in detail
# are left for the player to find (bow tooltips show rune effects with Alt).
# usage (from minecraft/): python -X utf8 ru_translation_tools/wiki_quests.py, then quests.py and build.py.
from quest_lib import *

TUTORIALS = '5EA21B61C2E147CB'
WEAPONS = '555B69C1AF8C1C7F'   # Simply Swords, Soulslike Weaponry, backpacks
SB = 'simplybows:'

bows = [
    Q('sb.start', [check('Got it', 'Понятно')], [50], icon=SB + 'echo_bow/echo_bow', shape='hexagon',
      title=('&a&lUnique Bows', '&a&lУникальные луки'), subtitle=('&7Simply Bows, beyond the first shot', '&7Simply Bows: что дальше'),
      desc=[('&7Eight unique bows, each with its own ability: flower fields, frost fans, bees, bubbles, blossom storms, tremors, echoing phantom bows and constellations. The first seven are listed in the &eSimply Swords&7 chapter.',
             '&7Восемь уникальных луков, у каждого своя способность: цветочные поля, веер ледяных стрел, пчёлы, пузыри, вихри лепестков, землетрясения, призрачные луки-эхо и созвездия. Первые семь перечислены в главе &eSimply Swords&7.'),
            ('&7They are found in structure chests (about 2%%, some places are far more generous). Every bow can be &eupgraded&7 - this chapter explains how.',
             '&7Их находят в сундуках структур (около 2%%, в некоторых местах заметно чаще). Каждый лук можно &eулучшить&7 — об этом и эта глава.')]),
    Q('sb.cosmic', [item(SB + 'cosmic_bow/cosmic_bow')], [400], icon=SB + 'cosmic_bow/cosmic_bow', deps=['sb.start'], shape='pentagon',
      title=('&dStarweave', '&dЗвездоплёт'), subtitle=('&7The eighth bow', '&7Восьмой лук'),
      desc=[('&7Its arrows attach damaging &dconstellations&7 to enemies. The rarest of the eight - keep looting.',
             '&7Его стрелы прикрепляют к врагам ранящие &dсозвездия&7. Самый редкий из восьми — продолжайте обыскивать сундуки.')]),
    info('sb.anvil', ('&eUpgrades', '&eУлучшения'), [
        ('&7Upgrades are applied at an &eanvil&7: the unique bow in the left slot, the component in the right one.',
         '&7Улучшения ставятся на &eнаковальне&7: уникальный лук — в левый слот, компонент — в правый.'),
        ('&7A bow has &e3 upgrade slots&7, and no more than &e2&7 of one kind. Hold &eAlt&7 over a bow to see what each upgrade does for it.',
         '&7У лука &e3 слота&7 улучшений, и не больше &e2&7 одного вида. Зажмите &eAlt&7 над луком — увидите, что именно даёт ему каждое улучшение.')], ['sb.start']),
    Q('sb.string', [item(SB + 'upgrades/enchanted_bow_string')], [150], icon=SB + 'upgrades/enchanted_bow_string', deps=['sb.anvil'],
      title=('Enchanted Bow-String', 'Зачарованная тетива'),
      desc=[('&7Widens the ability: bigger radius, more arrows or bees, longer effects - it depends on the bow. Found in structure chests (about one chest in five).',
             '&7Расширяет способность: больше радиус, больше стрел или пчёл, дольше эффекты — зависит от лука. Встречается в сундуках структур (примерно в каждом пятом).')]),
    Q('sb.frame', [item(SB + 'upgrades/reinforced_bow_frame')], [150], icon=SB + 'upgrades/reinforced_bow_frame', deps=['sb.anvil'],
      title=('Reinforced Bow-Frame', 'Усиленный каркас'),
      desc=[('&7Makes the ability hit harder: each frame adds about &e+55%%&7 ability damage. Same chests, same odds as the string.',
             '&7Делает способность сильнее: каждый каркас добавляет около &e+55%%&7 к урону способности. Те же сундуки, те же шансы, что и у тетивы.')]),
    Q('sb.rune', [anyof(*[SB + 'upgrades/rune_etching_' + r for r in ('pain', 'grace', 'bounty', 'chaos')])], [300],
      icon=SB + 'upgrades/rune_etching_chaos', deps=['sb.string', 'sb.frame'], shape='pentagon',
      title=('&5Rune Etchings', '&5Рунная гравировка'), subtitle=('&7Pain, Grace, Bounty, Chaos', '&7Боль, Милость, Щедрость, Хаос'),
      desc=[('&7A rune does not make the bow stronger - it &echanges how its ability works&7. One rune per bow.',
             '&7Руна не усиливает лук — она &eменяет то, как работает его способность&7. Одна руна на лук.'),
            ('&cPain&7 leans into damage, &aGrace&7 into helping allies, &6Bounty&7 into spoils and numbers, &5Chaos&7 into something strange. What exactly - the bow will tell you (Alt).',
             '&cБоль&7 уводит в урон, &aМилость&7 — в помощь союзникам, &6Щедрость&7 — в добычу и количество, &5Хаос&7 — во что-то странное. Что именно — подскажет сам лук (Alt).'),
            ('&7Runes are rare: about 3%% of structure chests. Ancient sculk cities are much more generous.',
             '&7Руны редки: около 3%% сундуков структур. В древних скалк-городах — намного щедрее.')]),
    info('sb.ranged', ('&bArcher Builds', '&bСборки лучника'), [
        ('&7Bow abilities scale with your &eranged damage&7 attribute (Ranged Weapon API) - the same stat archer gear, talents and enchantments raise.',
         '&7Способности луков растут от атрибута &eурона дальнего боя&7 (Ranged Weapon API) — того же, что поднимают снаряжение лучника, таланты и зачарования.')], ['sb.start']),
]

TR = 'minecraft:'
TEMPLATES = [TR + n + '_armor_trim_smithing_template' for n in
             ('sentry', 'dune', 'coast', 'wild', 'ward', 'eye', 'vex', 'tide', 'snout', 'rib', 'spire', 'wayfinder', 'shaper', 'silence', 'raiser', 'host')]
trims = [
    Q('tr.start', [anyof(*TEMPLATES)], [100], icon=TR + 'sentry_armor_trim_smithing_template', shape='hexagon',
      title=('&b&lArmor Trims', '&b&lОтделка брони'), subtitle=('&7Not just for looks', '&7Не только для красоты'),
      desc=[('&7In this pack a trim gives its armor piece an &eeffect&7 decided by the trim &ematerial&7 - the pattern only changes the look.',
             '&7В этой сборке отделка даёт части брони &eэффект&7, который зависит от &eматериала&7 отделки, — узор меняет только внешний вид.'),
            ('&7Smithing table: template in the first slot, armor in the middle, material in the last. Templates come from structures; a template can be copied with 7 diamonds and its base block. Search "Trim" in EMI.',
             '&7Кузнечный стол: шаблон в первый слот, броня в средний, материал в последний. Шаблоны находят в структурах; шаблон можно скопировать за 7 алмазов и его исходный блок. Поищите «Trim» в EMI.'),
            ('&cA trim cannot be removed.&7 Most effects &estack&7 - four trimmed pieces give four times the bonus - so plan the set.',
             '&cОтделку нельзя снять.&7 Большинство эффектов &eскладываются&7 — четыре отделанные части дают четырёхкратный бонус, — так что продумайте комплект.')]),
    Q('tr.war', [check('Got it', 'Понятно')], [75], icon=TR + 'diamond', deps=['tr.start'], title=('&cFor Battle', '&cДля боя'),
      desc=[('&bDiamond&7 - 2.5%% less damage per piece. &8Netherite&7 - 25%% less fire and lava damage per piece (four = immune), the piece does not burn.',
             '&bАлмаз&7 — на 2,5%% меньше урона за часть. &8Незерит&7 — на 25%% меньше урона от огня и лавы за часть (четыре — полный иммунитет), сама вещь не горит.'),
            ('&6Enchanted golden apple&7 - absorption hearts slowly build up (faster with more pieces). &cFire charge&7 - whoever hits you catches fire.',
             '&6Зачарованное золотое яблоко&7 — понемногу накапливает поглощение (чем больше частей, тем быстрее). &cОгненный шар&7 — ударивший вас загорается.'),
            ('&5Chorus fruit&7 - 25%% chance to dodge an End creature\'s hit with a short teleport. &3Ender pearl&7 - 7.5%% to dodge any hit, but water and rain hurt you.',
             '&5Плод хоруса&7 — 25%% шанс увернуться от удара существа Края коротким телепортом. &3Жемчуг Края&7 — 7,5%% увернуться от любого удара, но вода и дождь вас ранят.')]),
    Q('tr.road', [check('Got it', 'Понятно')], [75], icon=TR + 'redstone', deps=['tr.start'], title=('&aFor the Road', '&aДля дороги'),
      desc=[('&cRedstone&7 - +10%% movement speed per piece. &6Copper&7 - +5%% swim speed per piece (not together with Depth Strider or Dolphin\'s Grace). &6Leather&7 - higher step.',
             '&cРедстоун&7 — +10%% к скорости бега за часть. &6Медь&7 — +5%% к скорости плавания за часть (не вместе с подводной ходьбой и грацией дельфина). &6Кожа&7 — выше шаг.'),
            ('&aSlime ball&7 - less fall damage, more knockback; on boots you bounce instead of taking fall damage. &fSilver&7 - at night, in the Nether and the End: more damage, attack speed, speed, jump and sight.',
             '&aСлизь&7 — меньше урона от падения, но сильнее отбрасывание; на ботинках вы отскакиваете вместо удара. &fСеребро&7 — ночью, в Незере и Крае: больше урона, скорости атаки, бега, прыжка и лучше зрение.')]),
    Q('tr.craft', [check('Got it', 'Понятно')], [75], icon=TR + 'quartz', deps=['tr.start'], title=('&eFor Work', '&eДля работы'),
      desc=[('&7Iron&7 - faster mining. &fQuartz&7 - +5%% experience per piece. &9Lapis&7 - the piece takes better enchantments.',
             '&7Железо&7 — быстрее копаете. &fКварц&7 — +5%% опыта за часть. &9Лазурит&7 — вещь лучше зачаровывается.'),
            ('&8Coal&7 - vanilla furnaces within 5 blocks of you cook twice as fast. &aEmerald&7 - villagers give a 12.5%% discount per piece.',
             '&8Уголь&7 — обычные печи в 5 блоках от вас готовят вдвое быстрее. &aИзумруд&7 — жители дают скидку 12,5%% за часть.'),
            ('&8&oThe experience bonus is a nicety, not a farm: levels come fastest from real progress.', '&8&oБонус к опыту — приятная мелочь, а не ферма: быстрее всего уровни даёт настоящее продвижение.')]),
    Q('tr.peace', [check('Got it', 'Понятно')], [75], icon=TR + 'nether_brick', deps=['tr.start'], title=('&dLet Them Be', '&dОставьте меня в покое'),
      desc=[('&6Gold&7 - piglins ignore you (not brutes). &4Nether brick&7 - 1 piece: blazes ignore you, 2: wither skeletons too, 4: piglins become hostile.',
             '&6Золото&7 — пиглины вас не трогают (кроме громил). &4Незерский кирпич&7 — 1 часть: ифриты не нападают, 2: и скелеты-иссушители тоже, 4: пиглины становятся врагами.'),
            ('&3Prismarine&7 - guardians ignore you; four pieces also shield you from the elder guardian\'s fatigue. &fPlatinum&7 - illagers ignore you.',
             '&3Призмарин&7 — стражи вас не трогают; четыре части ещё и защищают от усталости древнего стража. &fПлатина&7 — иллагеры вас не трогают.'),
            ('&7Rabbit hide&7 - animals do not run from you. &3Echo shard&7 - sculk sensors notice you from a shorter distance.',
             '&7Кроличья шкурка&7 — животные от вас не убегают. &3Эхо-осколок&7 — скалк-датчики замечают вас с меньшего расстояния.')]),
    info('tr.plan', ('&bPlanning a Set', '&bКак собрать комплект'), [
        ('&7Silver and platinum come from the tech mods (Tech Reborn, Modern Industrialization). Mixing materials is allowed - each piece gives its own effect.',
         '&7Серебро и платину дают технические моды (Tech Reborn, Modern Industrialization). Материалы можно смешивать — каждая часть даёт свой эффект.'),
        ('&7Hover a trimmed piece: the tooltip shows its effect.', '&7Наведите на отделанную вещь — подсказка покажет её эффект.')], ['tr.start']),
]

notes = [
    Q('vn.start', [check('Got it', 'Понятно')], [50], icon='minecraft:writable_book', shape='hexagon',
      title=('&6&lTraveler\'s Handbook', '&6&lСправочник путника'), subtitle=('&7Things worth knowing', '&7Что полезно знать'),
      desc=[('&7Short answers to questions every traveler asks sooner or later.', '&7Короткие ответы на вопросы, которые рано или поздно задаёт каждый путник.')]),
    Q('vn.energy', [check('Got it', 'Понятно')], [50], icon='techreborn:red_cell_battery', deps=['vn.start'], title=('&eOne Energy', '&eЕдиная энергия'),
      desc=[('&7Power from any mod works in any other: a Create alternator can feed a Tech Reborn machine, a Powah generator can charge anything. Different units convert &e1 to 1&7.',
             '&7Энергия любого мода подходит любому другому: генератор Create питает машину Tech Reborn, генератор Powah заряжает что угодно. Разные единицы переводятся &e1 к 1&7.')]),
    Q('vn.spawner', [anyof('botania:spawner_mover', 'ae2:spatial_io_port')], [100], icon='botania:spawner_mover', deps=['vn.start'],
      title=('Moving a Spawner', 'Как перенести спавнер'),
      desc=[('&7A wrench will not pick a spawner up. The easiest way is Botania\'s &eLife Aggregator&7; AE2 &eSpatial IO&7 moves almost anything; a Create minecart contraption works for short distances.',
             '&7Ключом спавнер не поднять. Проще всего — &eживосборник&7 из Botania; &eпространственный ввод-вывод&7 AE2 переносит почти что угодно; на короткие расстояния подойдёт вагонеточный механизм Create.'),
            ('&7A spawner only works with a player nearby - chunk loading alone will not run it.', '&7Спавнер работает, только если рядом игрок, — одна прогрузка чанков его не запустит.')]),
    Q('vn.unique', [item('simplyswords:contained_remnant')], [250], icon='simplyswords:contained_remnant', deps=['vn.start'], shape='pentagon',
      title=('&5Unique Weapons', '&5Уникальное оружие'),
      desc=[('&7Unique Simply Swords drop from the great bosses of this world - by chance, with no guaranteed drop after a number of fights.',
             '&7Уникальные клинки Simply Swords выпадают с великих боссов этого мира — случайно, без гарантии после N боёв.'),
            ('&7The &eRunemaster&7 in Vaaz trades them, and his stock rotates - check back from time to time.',
             '&7В Ваазе их продаёт &eрунный мастер&7, и его товар меняется — заглядывайте время от времени.'),
            ('&7Smelt unwanted unique swords and craft a &5Contained Remnant&7. It turns into a random unique weapon... and some places of this world change it into something stronger. Which places - find out yourself.',
             '&7Переплавьте ненужные уникальные клинки и создайте &5Сдержанный остаток&7. Он превращается в случайное уникальное оружие... а некоторые места этого мира превращают его во что-то сильнее. Какие — узнайте сами.')]),
    Q('vn.seasons', [check('Got it', 'Понятно')], [50], icon='minecraft:carved_pumpkin', deps=['vn.start'], title=('&6Seasonal Events', '&6Праздничные события'),
      desc=[('&7Some questlines are tied to dates. &6The Scarred Night&7 is a Halloween chapter (October 20 - November 14 in the original pack): a special pumpkin, a special guest and a special reward.',
             '&7Некоторые цепочки квестов привязаны к датам. &6«Ночь шрамов»&7 — хэллоуинская глава (в оригинальной сборке с 20 октября по 14 ноября): особая тыква, особый гость и особая награда.'),
            ('&7In this build it is open all year, and its guest can be summoned any day.', '&7В этой сборке она открыта круглый год, а её гостя можно призвать в любой день.')]),
]

# 2026-11-21: Simply Bows left the pack in 4.1.9, chapter dropped
# chapter('simple_bows', WEAPONS, 3, SB + 'cosmic_bow/cosmic_bow', ('&a Unique Bows', '&a Уникальные луки'), bows, layout={'r1': 3.0})
chapter('armor_trims', TUTORIALS, 11, TR + 'sentry_armor_trim_smithing_template', ('&b Armor Trims', '&b Отделка брони'), trims, layout={'r1': 3.0})
chapter('vaaz_notes', TUTORIALS, 12, 'minecraft:writable_book', ("&6 Traveler's Handbook", '&6 Справочник путника'), notes, layout={'r1': 3.0})
save('cl_quests_wiki.json')
