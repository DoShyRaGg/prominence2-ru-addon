# Tutorial chapters for mods the quest book never explained (found by coverage2.py, 2026-11-05):
#   bestiary           (Exploration) - Mobs of Mythology creatures and Mutant Monsters
#   advanced_netherite (Tutorials)   - Advanced Netherite tiers and perks
#   monk               (Tutorials)   - Forcemaster class as reworked by Soulmaster (the "Monk")
# Facts: mobs_of_mythology EntityRegistry spawn rules (biome tags, groups) + config/mobs_of_mythology.properties
# (health, damage, kobolds don't steal), its loot tables and recipes; config/mutantmonsters-*.toml (spawn weight
# 0.05% of the vanilla mob, conversions) and the Chemical X brewing recipe (thick potion + a mutant trophy);
# advancednetherite recipes/tags (each tier = previous ingot + 4 iron/gold/emeralds/diamonds) and tooltips;
# forcemaster_rpg/soulmaster recipes, spells and spell assignments (knuckles cast from the spell book).
# Not mentioned: knuckles that need Loot n Explore templates (that mod is not in the pack).
# usage (from minecraft/): python -X utf8 ru_translation_tools/bestiary_quests.py, then quests.py and build.py.
from quest_lib import *

EXPLORATION = '3E586F2160161EEA'
TUTORIALS = '5EA21B61C2E147CB'
MOM = 'mobs_of_mythology:'
MUT = 'mutantmonsters:'
AN = 'advancednetherite:'
FM = 'forcemaster_rpg:'


def observe(entity, en, ru):
    return {'type': 'observation', 'observe_type': 5, 'to_observe': entity, 'title': t(en, ru)}


def potion(pid):
    return {'Count': 1, 'id': 'minecraft:potion', 'tag': {'Potion': pid}}


bestiary = [
    Q('bs.start', [check('Open the bestiary', 'Открыть бестиарий')], [50], icon=MUT + 'hulk_hammer', shape='hexagon',
      title=('&c&lBestiary', '&c&lБестиарий'), subtitle=('&7Know what you are fighting', '&7Знай, с кем дерёшься'),
      desc=[('&7Two families of creatures roam this world without a word in the guides: the creatures of myth - kobolds, drakes, the chupacabra - and the &cmutants&7, huge twisted versions of ordinary monsters.',
             '&7По этому миру бродят две семьи существ, о которых молчат все справочники: создания мифов — кобольды, дрейки, чупакабра — и &cмутанты&7, огромные искажённые версии обычных монстров.'),
            ('&8&oThe sporelings will tell you the rest. At length.', '&8&oОстальное расскажут споровики. Подробно.')]),

    # --- Mobs of Mythology
    info('bs.myth', ('&6Creatures of Myth', '&6Создания мифов'), [
        ('&7Each creature keeps to its own climate: kobolds to wet lands, drakes to dry badlands, the chupacabra to temperate woods and plains, sporelings to mushroom fields. Automatons guard ancient ruins in the mountains.',
         '&7Каждое существо держится своего климата: кобольды — влажных земель, дрейки — засушливых пустошей, чупакабра — умеренных лесов и равнин, споровики — грибных полей. Автоматоны стерегут древние руины в горах.')], ['bs.start']),
    Q('bs.kobold', [observe(MOM + 'kobold', 'Find: Kobold', 'Найти: кобольда')], [75], icon=MOM + 'kobold_spawn_egg', deps=['bs.myth'],
      title=('Kobold', 'Кобольд'), desc=[('&7Small reptile folk in packs of 2-4, in &ewet biomes&7 - swamps, jungles and other rainy places. Weak alone (2.5 damage), annoying in numbers. In this pack they do not steal items.',
                                         '&7Маленький народец ящеров, стайками по 2–4, во &eвлажных биомах&7 — болотах, джунглях и других дождливых местах. Поодиночке слабы (2,5 урона), толпой — назойливы. В этой сборке ничего не крадут.')]),
    Q('bs.kobold_warrior', [observe(MOM + 'kobold_warrior', 'Find: Kobold Warrior', 'Найти: воина-кобольда'), item(MOM + 'kobold_spear')], [125],
      icon=MOM + 'kobold_spear', deps=['bs.kobold'], title=('Kobold Warrior', 'Воин-кобольд'),
      desc=[('&7Armored kobolds (6 armor, 5.5 damage) in groups of 2-3. They drop &ekobold spears&7 and a few &aemeralds&7.',
             '&7Кобольды в броне (6 брони, 5,5 урона), группами по 2–3. Роняют &eкобольдские копья&7 и немного &aизумрудов&7.')]),
    Q('bs.chupacabra', [observe(MOM + 'chupacabra', 'Find: Chupacabra', 'Найти: чупакабру'), item(MOM + 'cooked_chupacabra_meat')], [100],
      icon=MOM + 'cooked_chupacabra_meat', deps=['bs.myth'], title=('Chupacabra', 'Чупакабра'),
      desc=[('&7A lone night hunter of &etemperate&7 lands: 16 health, 6 damage. Drops 1-3 pieces of meat - cook it in a furnace, smoker or on a campfire.',
             '&7Одинокий ночной охотник &eумеренных&7 земель: 16 здоровья, 6 урона. Роняет 1–3 куска мяса — пожарьте его в печи, коптильне или на костре.'),
            ('&8&oTastes like goat. Do not ask how we know.', '&8&oНа вкус как коза. Не спрашивайте, откуда мы знаем.')]),
    Q('bs.drake', [observe(MOM + 'drake', 'Find: Drake', 'Найти: дрейка')], [100], icon=MOM + 'drake_spawn_egg', deps=['bs.myth'],
      title=('Drake', 'Дрейк'), desc=[('&7A wingless dragon of &edry badlands&7 and deserts. 30 health, 5 damage. Leaves no trophy - only bragging rights.',
                                      '&7Бескрылый дракон &eзасушливых пустошей&7 и пустынь. 30 здоровья, 5 урона. Трофеев не оставляет — только повод похвастаться.')]),
    Q('bs.sporeling', [observe(MOM + 'sporeling', 'Find: Sporeling', 'Найти: споровика')], [75], icon=MOM + 'sporeling_spawn_egg', deps=['bs.myth'],
      title=('Sporeling', 'Споровик'), desc=[('&7Walking mushrooms of the &emushroom fields&7, in groups of 4-6. Red ones crack bad jokes, brown ones grumble about everything. Harmless - and they drop mushroom stew.',
                                             '&7Ходячие грибы &eгрибных полей&7, компаниями по 4–6. Красные сыплют дурными шутками, коричневые ворчат на всё подряд. Безобидны — и роняют грибной суп.'),
                                            ('&8&o"Is it 4:20 already?"', '&8&o«Уже 4:20?»')]),
    Q('bs.automaton', [observe(MOM + 'automaton', 'Find: Automaton', 'Найти: автоматона'), item(MOM + 'gear')], [200],
      icon=MOM + 'gear', deps=['bs.myth'], shape='pentagon', title=('&6Automaton', '&6Автоматон'),
      desc=[('&7A bronze guardian standing in ancient ruins in the &emountains&7. It ignores you until attacked - then it hits for 16 with 100 health behind it.',
             '&7Бронзовый страж древних руин в &eгорах&7. Не трогает вас, пока его не ударить, — а потом бьёт на 16 и держит 100 урона.'),
            ('&7Drops &eautomaton gears&7 and &ebronze ingots&7. Bronze is also an alloy: 4 copper + 4 iron ingots. Four bronze ingots make a gear.',
             '&7Роняет &eшестерни автоматона&7 и &eбронзовые слитки&7. Бронзу можно и сплавить: 4 медных + 4 железных слитка. Из четырёх бронзовых слитков — шестерня.')]),

    # --- Mutant Monsters
    info('bs.mutants', ('&4Mutants', '&4Мутанты'), [
        ('&7Zombies, skeletons, creepers and endermen sometimes come back &cmutated&7: huge, fast and many times stronger. They are very rare - about one in two thousand spawns - and appear wherever their ordinary cousins do.',
         '&7Зомби, скелеты, криперы и эндермены иногда появляются &cмутировавшими&7: огромными, быстрыми и в разы сильнее. Это очень редко — примерно один на две тысячи — и там же, где живут их обычные сородичи.'),
        ('&7Each mutant drops a unique trophy. Fight them with room to dodge, never in a tunnel.',
         '&7С каждого мутанта падает уникальный трофей. Сражайтесь там, где есть место увернуться, — только не в туннеле.')], ['bs.start']),
    Q('bs.zombie', [item(MUT + 'hulk_hammer')], [300], icon=MUT + 'hulk_hammer', deps=['bs.mutants'], title=('&cMutant Zombie', '&cЗомби-мутант'),
      desc=[('&7It slams the ground and keeps getting back up. When it falls, set it on fire with &eflint and steel&7 before it rises again.',
             '&7Бьёт по земле и снова и снова поднимается. Когда он упадёт, подожгите его &eогнивом&7, пока он не встал.'),
            ('&7Trophy: the &eHulk Hammer&7 - smashes the ground in front of you.', '&7Трофей: &eмолот Халка&7 — обрушивает землю перед вами.')]),
    Q('bs.skeleton', [item(MUT + 'mutant_skeleton_chestplate')], [300], icon=MUT + 'mutant_skeleton_chestplate', deps=['bs.mutants'],
      title=('&cMutant Skeleton', '&cСкелет-мутант'),
      desc=[('&7Shoots a volley of huge arrows. When it dies it falls apart - gather the &eribs, limbs, pelvis, shoulder pads and skull&7.',
             '&7Стреляет залпом огромных стрел. Умирая, рассыпается на части — соберите &eрёбра, кости конечностей, таз, наплечники и череп&7.'),
            ('&7From the parts craft &eMutant Skeleton armor&7: 6 ribs make a rib cage, rib cage + arms make the chestplate.',
             '&7Из частей собирается &eброня скелета-мутанта&7: из 6 рёбер — грудная клетка, из клетки и рук — нагрудник.')]),
    Q('bs.creeper', [item(MUT + 'creeper_shard')], [300], icon=MUT + 'creeper_shard', deps=['bs.mutants'], title=('&cMutant Creeper', '&cКрипер-мутант'),
      desc=[('&7A huge creeper that blows up more than once. A charged one goes off with a massive blast when it dies.',
             '&7Огромный крипер, который взрывается не один раз. Заряженный при смерти устраивает мощнейший взрыв.'),
            ('&7Trophy: the &eCreeper Shard&7. With 4 iron ingots it makes a &eCreeper Minion Tracker&7 - creeper minions hatched from eggs will obey you.',
             '&7Трофей: &eосколок крипера&7. С 4 железными слитками из него выходит &eтрекер миньонов&7 — вылупившиеся из яиц криперы-миньоны будут вас слушаться.')]),
    Q('bs.enderman', [item(MUT + 'endersoul_hand')], [400], icon=MUT + 'endersoul_hand', deps=['bs.mutants'], shape='pentagon',
      title=('&5Mutant Enderman', '&5Эндермен-мутант'),
      desc=[('&7Throws blocks with four arms, teleports and summons its clones. Kill it with a block it threw at you for an achievement.',
             '&7Швыряет блоки четырьмя руками, телепортируется и вызывает клонов. Убейте его брошенным в вас блоком — получите достижение.'),
            ('&7Trophy: the &eEndersoul Hand&7 - teleports you up to 128 blocks to where you look.',
             '&7Трофей: &eрука Эндердуши&7 — переносит на 128 блоков туда, куда вы смотрите.')]),
    Q('bs.chemical_x', [{'type': 'item', 'item': potion(MUT + 'chemical_x'), 'match_nbt': True, 'weak_nbt_match': True,
                         'title': t('Potion of Chemical X', 'Зелье «Химикат X»')}], [300], icon=potion(MUT + 'chemical_x'),
      deps=['bs.zombie', 'bs.skeleton', 'bs.creeper', 'bs.enderman'], title=('&2Chemical X', '&2Химикат X'),
      desc=[('&7Brew a &ethick potion&7 (water bottle + glowstone dust), then add any mutant trophy - hammer, shard, hand or skull.',
             '&7Сварите &eгустое зелье&7 (бутылка воды + светокаменная пыль), затем добавьте любой трофей мутанта — молот, осколок, руку или череп.'),
            ('&7Turn it into a splash potion with gunpowder and throw it at a zombie, skeleton, creeper, enderman or snow golem and it becomes a mutant. A pig that has eaten a fermented spider eye becomes a &eSpider-Pig&7.',
             '&7Сделайте его взрывным (порох) и бросьте в зомби, скелета, крипера, эндермена или снеговика — получится мутант. Свинья, съевшая маринованный паучий глаз, станет &eсвиньёй-пауком&7.'),
            ('&8&oA mutant snow golem is on your side. The others are not.', '&8&oСнеговик-мутант будет на вашей стороне. Остальные — нет.')]),
]

netherite = [
    Q('an.start', [item('minecraft:netherite_ingot')], [100], icon=AN + 'netherite_diamond_ingot', shape='hexagon',
      title=('&5&lBeyond Netherite', '&5&lДальше незерита'), subtitle=('&7Four more tiers', '&7Ещё четыре ступени'),
      desc=[('&7Netherite is not the end. Each step adds a metal to the previous ingot: netherite + 4 iron, then + 4 gold, + 4 emeralds and finally + 4 diamonds.',
             '&7Незерит — не предел. Каждая ступень — это слиток предыдущей плюс металл: незерит + 4 железа, затем + 4 золота, + 4 изумруда и, наконец, + 4 алмаза.'),
            ('&7Gear is upgraded at a &esmithing table&7 with a netherite upgrade template and the new ingot. Every tier is stronger and adds perks of its own.',
             '&7Снаряжение улучшается на &eкузнечном столе&7 шаблоном незеритового улучшения и новым слитком. Каждая ступень сильнее и даёт свои бонусы.')]),
    Q('an.iron', [item(AN + 'netherite_iron_ingot')], [150], icon=AN + 'netherite_iron_ingot', deps=['an.start'], title=('Netherite-Iron', 'Незерит-железо'),
      desc=[('&7Armor: &ephantoms&7 leave you alone. Pickaxe: extra raw iron from iron ores. Sword: extra phantom membranes.',
             '&7Броня: &eфантомы&7 оставляют вас в покое. Кирка: дополнительное сырое железо с железной руды. Меч: больше мембран фантомов.')]),
    Q('an.gold', [item(AN + 'netherite_gold_ingot')], [200], icon=AN + 'netherite_gold_ingot', deps=['an.iron'], title=('&6Netherite-Gold', '&6Незерит-золото'),
      desc=[('&7Armor: &epiglins&7 stay calm, no golden armor needed. Pickaxe: extra raw gold. Sword: extra gold from piglins and zombified piglins.',
             '&7Броня: &eпиглины&7 спокойны, и золотые доспехи не нужны. Кирка: больше сырого золота. Меч: больше золота с пиглинов и зомби-пиглинов.')]),
    Q('an.emerald', [item(AN + 'netherite_emerald_ingot')], [250], icon=AN + 'netherite_emerald_ingot', deps=['an.gold'], title=('&aNetherite-Emerald', '&aНезерит-изумруд'),
      desc=[('&7Armor: &eendermen&7 do not mind your stare. Pickaxe: extra emeralds. Sword: extra ender pearls.',
             '&7Броня: &eэндермены&7 не злятся на ваш взгляд. Кирка: больше изумрудов. Меч: больше жемчуга Края.')]),
    Q('an.diamond', [item(AN + 'netherite_diamond_ingot')], [400], icon=AN + 'netherite_diamond_ingot', deps=['an.emerald'], shape='pentagon',
      title=('&bNetherite-Diamond', '&bНезерит-алмаз'),
      desc=[('&7The top tier with the strongest stats. Pickaxe: extra diamonds.',
             '&7Вершина с лучшими характеристиками. Кирка: больше алмазов.'),
            ('&8&oCraft the netherite-diamond hoe, then visit a psychologist. (Actual advancement.)', '&8&oСкрафтите незерит-алмазную мотыгу, а потом сходите к психологу. (Это настоящее достижение.)')]),
    info('an.perks', ('&ePerks', '&eБонусы'), [
        ('&7Hold &eShift&7 over any advanced netherite item to see all of its perks. Hoes of these tiers also give extra crops at harvest.',
         '&7Зажмите &eShift&7 над любым предметом продвинутого незерита — увидите все его бонусы. Мотыги этих ступеней ещё и дают дополнительный урожай.')], ['an.start']),
]

monk = [
    Q('mk.start', [item(FM + 'forcemaster_spell_book')], [100], icon=FM + 'iron_knuckle', shape='hexagon',
      title=('&6&lPath of the Monk', '&6&lПуть монаха'), subtitle=('&7Fists, soul and discipline', '&7Кулаки, душа и дисциплина'),
      desc=[('&7The monk fights with &eknuckles&7 and spends &esoul power&7. The monk spell book is crafted from a book, leather, an amethyst shard and lapis.',
             '&7Монах сражается &eкастетами&7 и тратит &eсилу души&7. Книга заклинаний монаха собирается из книги, кожи, осколка аметиста и лазурита.'),
            ('&7Put the book in your spell book slot and learn its spells at a &eSpell Binding Table&7. Knuckles have no spells of their own - they cast what the book knows.',
             '&7Положите книгу в слот книги заклинаний и выучите её заклинания на &eстоле связывания&7. У кастетов своих заклинаний нет — они колдуют то, что знает книга.')]),
    Q('mk.knuckle', [item(FM + 'iron_knuckle')], [100], icon=FM + 'iron_knuckle', deps=['mk.start'], title=('Knuckles', 'Кастеты'),
      desc=[('&7Wooden, stone, iron, gold and diamond knuckles are crafted; netherite ones come from diamond knuckles at a smithing table. Later: the &cRuby Knuckle&7 (netherite knuckle + nether ruby) and the &bAeternium Knuckle&7 (5 aeternium ingots from the End).',
             '&7Деревянные, каменные, железные, золотые и алмазные кастеты крафтятся, незеритовые — из алмазных на кузнечном столе. Дальше: &cрубиновый кастет&7 (незеритовый + незерский рубин) и &bэтерниевый&7 (5 этерниевых слитков из Края).')]),
    Q('mk.spells', [check('Got it', 'Понятно')], [100], icon=FM + 'forcemaster_spell_book', deps=['mk.start'], title=('&dSpells', '&dЗаклинания'),
      desc=[('&eStonehand&7 - knuckle hits may stun. &eBurst Crack&7 - smash the ground, launching enemies, and gain 5 levels of &eSoul Overflow&7. &eSonichand&7 - a flurry of vacuum punches.',
             '&eКаменная рука&7 — удары кастетами могут оглушить. &eТреск разлома&7 — удар оземь подбрасывает врагов и даёт 5 уровней &eпереполнения души&7. &eЗвуковая рука&7 — шквал вакуумных ударов.'),
            ('&eBaraqijal Esna&7 - the target takes more soul damage and hits weaker. &eAsalraalaikum&7 - a charged finisher. &eBelial Smashing&7 - a charge that knocks enemies up. &eArcane Blast&7 - piercing bolts.',
             '&eБаракиджал Эсна&7 — цель получает больше урона душой и бьёт слабее. &eАсалраалайкум&7 — заряженный добивающий удар. &eСокрушение Белиала&7 — рывок, подбрасывающий врагов. &eТайный взрыв&7 — пробивающие залпы.')]),
    Q('mk.oriene', [item(FM + 'oriene_chest')], [75], icon=FM + 'oriene_chest', deps=['mk.knuckle'], title=('Oriene Set', 'Комплект Ориен'),
      desc=[('&7The first monk outfit: wool and leather. Light, but it already adds to soul power.', '&7Первое одеяние монаха: шерсть и кожа. Лёгкое, но уже прибавляет силы души.')]),
    Q('mk.phasleb', [item(FM + 'phasleb_chest')], [150], icon=FM + 'phasleb_chest', deps=['mk.oriene'], title=('&ePhasleb Set', '&eКомплект Фаслеб'),
      desc=[('&7The second tier, made with gold. The exact recipe is in EMI.', '&7Вторая ступень, с золотом. Точный рецепт — в EMI.')]),
    Q('mk.aken', [item(FM + 'aken_chest')], [300], icon=FM + 'aken_chest', deps=['mk.phasleb'], shape='pentagon', title=('&5Aken Set', '&5Комплект Акен'),
      desc=[('&7Phasleb pieces upgraded with netherite at a smithing table - the monk\'s best armor.',
             '&7Части Фаслеба, улучшенные незеритом на кузнечном столе, — лучшая броня монаха.')]),
]

chapter('bestiary', EXPLORATION, 8, MUT + 'hulk_hammer', ('&c Bestiary', '&c Бестиарий'), bestiary, layout={'r1': 3.4})
chapter('advanced_netherite', TUTORIALS, 9, AN + 'netherite_diamond_ingot', ('&5 Beyond Netherite', '&5 Дальше незерита'), netherite, layout={'r1': 3.0})
chapter('monk', TUTORIALS, 10, FM + 'iron_knuckle', ('&6 Path of the Monk', '&6 Путь монаха'), monk, layout={'r1': 3.0})
save('cl_quests_bestiary.json')
