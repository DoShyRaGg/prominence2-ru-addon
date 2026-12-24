# Tutorial chapters for mechanics the Prominence quests never explain:
#   mythic_mounts  (Exploration) - Mythic Mounts: where each mount lives, taming food and chance, riding, commands, breeding
#   night_sky      (Tutorials)   - Enhanced Celestials 2 lunar events and what each one changes
#   survivor_notes (Tutorials)   - YIGD graves, the enchantment limit (Sortilege until 4.2.0, Enchanting Limiter since 4.3.0), Ancient Trials minibosses
# Numbers come from config/MythicMountsConfig.json, the Enhanced Celestials data packs, config/yigd.json,
# config/sortilege.sol.json (4.3.0: config/enchanting_limiter.json5, same limits) and config/rpg-minibosses/server_v6.json5 (checked 2026-11-04).
# usage (from minecraft/): python -X utf8 ru_translation_tools/adventure_quests.py, then quests.py and build.py (README steps 3 and 6).
import glob, re, zipfile
from quest_lib import *

EXPLORATION = '3E586F2160161EEA'
TUTORIALS = '5EA21B61C2E147CB'
MM = 'mythicmounts:'
RB = 'rpg-minibosses:'

textures = set()
for j in glob.glob('mods/*.jar'):
    try:
        for n in zipfile.ZipFile(j).namelist():
            m = re.match(r'assets/([^/]+)/(textures/.+\.png)$', n)
            if m:
                textures.add(m.group(1) + ':' + m.group(2))
    except Exception:
        pass


def deco(*imgs):
    return [i for i in imgs if i[0].startswith('minecraft:') or i[0] in textures]


def observe(entity, en, ru):
    """Look at an entity of this type (FTB ObservationTask, observe_type 5 = ENTITY_TYPE)."""
    return {'type': 'observation', 'observe_type': 5, 'to_observe': entity, 'title': t(en, ru)}


def egg(name):
    return MM + name + '_spawn_egg'


def mount(key, name, deps, title, where, food, extra=(), rewards=(150,), shape=None, size=None):
    """A creature quest: find it (look at it), with habitat, taming food and a tip."""
    desc = [where, food] + list(extra)
    plain = [re.sub(r'&[0-9a-fk-or]', '', x) for x in title]
    return Q(key, [observe(MM + name, 'Find: ' + plain[0], 'Найти: ' + plain[1])], list(rewards),
             title=title, icon=egg(name), deps=deps, desc=desc, shape=shape, size=size)


GUIDE = {'Count': 1, 'id': 'patchouli:guide_book', 'tag': {'patchouli:book': 'mythicmounts:mythical_mounts'}}

mounts = [
    Q('mm.start', [check('Saddle up!', 'По сёдлам!')], [50, (GUIDE, 1)], icon=MM + 'summoning_staff',
      title=('&6&lMythic Mounts', '&6&lМифические скакуны'), shape='hexagon',
      subtitle=('&714 legendary steeds waiting for a rider', '&714 легендарных скакунов ждут всадника'),
      desc=[('&7Dragons, griffons, a firebird and eleven more legendary creatures roam the world. Every one of them can be tamed, saddled and ridden - if you know what it likes to eat.',
             '&7По миру бродят драконы, грифоны, жар-птица и ещё одиннадцать легендарных существ. Любое из них можно приручить, оседлать и объездить — если знать, чем его угостить.'),
            ('&7The reward is the &eMythical Mounts&7 guide: habitats, taming items and stats of every creature. Lost it? Right-click any mount with a plain &ebook&7 for a new copy.',
             '&7Награда — справочник &eMythical Mounts&7: места обитания, лакомства для приручения и характеристики каждого существа. Потеряли? Нажмите ПКМ обычной &eкнигой&7 по любому скакуну — получите новый.'),
            ('&8&oNo, you cannot ride the Ender Dragon. We asked.', '&8&oНет, на драконе Края покататься не получится. Мы спрашивали.')]),

    # --- taming, riding and gear
    info('mm.taming', ('&e&lTaming', '&e&lПриручение'), [
        ('&7Every mount has its own &etaming items&7. Right-click a wild mount with one: each try eats one item and has a &e10%&7 chance to work. The &cDragon&7 agrees only 5% of the time, the &cNightmare&7 just 3%.',
         '&7У каждого скакуна свои &eлакомства для приручения&7. Нажмите ПКМ таким предметом по дикому существу: каждая попытка съедает один предмет и срабатывает с шансом &e10%&7. &cДракон&7 соглашается лишь в 5% случаев, &cКошмар&7 — всего в 3%.'),
        ('&7Grey smoke means &cnot yet&7. Hearts mean &asuccess&7: the mount sits down and is yours.',
         '&7Серый дым — &cпока нет&7. Сердечки — &aуспех&7: скакун садится и теперь ваш.'),
        ('&7The old-school way works too: climb on with an empty hand and hold on. Every ride makes it a little more used to you, until one day it accepts you - just like a horse.',
         '&7Старый способ тоже работает: заберитесь на существо с пустой рукой и держитесь. С каждой поездкой оно привыкает к вам, пока однажды не признает — совсем как лошадь.'),
        ('&8&oBring a full stack. Trust us.', '&8&oБерите полный стак. Поверьте на слово.')], ['mm.start'],
        subtitle=('&7Food, patience and a little luck', '&7Еда, терпение и немного удачи')),
    Q('mm.saddle', [item('minecraft:saddle')], [100], title=('&6Saddle Up', '&6Под седло'), icon='minecraft:saddle', deps=['mm.taming'],
      desc=[('&7A tame mount needs a saddle before you can steer it. Right-click it with a saddle, then right-click with an empty hand to climb on.',
             '&7Прирученному скакуну нужно седло, иначе им не управлять. Нажмите ПКМ седлом по существу, затем ПКМ пустой рукой, чтобы сесть верхом.')]),
    info('mm.riding', ('&bRiding Techniques', '&bТехника верховой езды'), [
        ('&7Flying mounts take off when you press &eJump&7 several times in a row - keep tapping to gain height.',
         '&7Летающие скакуны взлетают, если нажать &eпрыжок&7 несколько раз подряд — продолжайте нажимать, чтобы набрать высоту.'),
        ('&7Swimming mounts dash forward when you press Jump in the water.', '&7Водные скакуны делают рывок вперёд, если нажать прыжок в воде.'),
        ('&7A mount on a &elead&7 will not take off. Handy for parking a dragon.', '&7Скакун на &eповодке&7 не взлетит. Удобно, чтобы припарковать дракона.')], ['mm.saddle']),
    Q('mm.armor', [anyof('minecraft:leather_horse_armor', 'minecraft:iron_horse_armor', 'minecraft:golden_horse_armor', 'minecraft:diamond_horse_armor')], [100],
      title=('Barding', 'Конская броня'), icon='minecraft:iron_horse_armor', deps=['mm.saddle'],
      desc=[('&7Battle mounts wear ordinary horse armor. Right-click the mount with it.', '&7Боевые скакуны носят обычную конскую броню. Нажмите ею ПКМ по существу.')]),
    Q('mm.pack', [item('minecraft:chest')], [100], title=('Pack Saddle', 'Вьючное седло'), icon='minecraft:chest', deps=['mm.saddle'],
      desc=[('&7Right-click a saddled mount with a chest to turn the saddle into a pack saddle. The bigger the creature, the more it carries: from 2 slots on a Giant Moth up to 10 on an Archelon.',
             '&7Нажмите сундуком ПКМ по осёдланному скакуну, и седло станет вьючным. Чем крупнее существо, тем больше оно несёт: от 2 ячеек у гигантского мотылька до 10 у архелона.'),
            ('&7To open it, &esneak and right-click twice quickly&7. Shears take the chest off again - everything inside falls out.',
             '&7Чтобы открыть вьюк, &eкрадитесь и дважды быстро нажмите ПКМ&7. Ножницы снимают сундук обратно — всё содержимое выпадет.')]),

    # --- staff, commands, care
    Q('mm.staff', [item(MM + 'summoning_staff')], [150], title=('&d&lSummoning Staff', '&d&lПосох призыва'), icon=MM + 'summoning_staff', deps=['mm.start'],
      subtitle=('&7Whistle for your ride', '&7Свистните — и скакун рядом'),
      desc=[('&7Feathers, sticks, an ender pearl, a name tag and a bell. Right-click your mount with the staff to link it, then use the staff anywhere to call it to your side.',
             '&7Перья, палки, жемчуг Края, бирка и колокол. Нажмите посохом ПКМ по своему скакуну, чтобы привязать его, а потом в любой момент призывайте его к себе.'),
            ('&7The range is huge, but not endless: if the mount is too far away, the staff fails.', '&7Дальность огромная, но не бесконечная: если скакун слишком далеко, посох не сработает.'),
            ('&8&oMounts are not psychic. Yet.', '&8&oСкакуны не телепаты. Пока что.')]),
    info('mm.commands', ('&eCommands', '&eКоманды'), [
        ('&7Right-click your mount with a &estick&7 (or the staff) to cycle its orders: &aFollow&7 - &eSit&7 - &bWander&7.',
         '&7Нажмите ПКМ &eпалкой&7 (или посохом) по своему скакуну, чтобы переключать приказы: &aследовать&7 — &eсидеть&7 — &bгулять&7.'),
        ('&7A wandering mount stays within 16 blocks of the spot where you last got off - fence a paddock there, and flyers will circle above it without getting lost.',
         '&7Гуляющий скакун не отходит дальше 16 блоков от места, где вы спешились в последний раз. Огородите там загон — и летуны будут кружить над ним, не теряясь.'),
        ('&7Only the owner can give orders.', '&7Приказы отдаёт только хозяин.')], ['mm.staff']),
    info('mm.care', ('&aCare and Pats', '&aУход и ласка'), [
        ('&7Sneak and right-click to &epat&7 your mount. It does nothing useful. It is still the best button in the mod.',
         '&7Крадитесь и нажмите ПКМ, чтобы &eпогладить&7 скакуна. Пользы никакой. И всё равно это лучшая кнопка в моде.'),
        ('&7To heal a mount, feed it its usual food, throw splash potions of healing, or let it rest - sleeping mounts slowly regain health.',
         '&7Чтобы вылечить скакуна, покормите его привычной едой, бросьте взрывное зелье исцеления или дайте отдохнуть — во сне скакуны понемногу восстанавливают здоровье.')], ['mm.staff']),
    info('mm.breeding', ('&dBreeding', '&dРазведение'), [
        ('&7Two tame mounts at full health, each fed its breeding item, at least one of them standing - and you get a baby that inherits health, speed and coloring. Sometimes with a mutation.',
         '&7Два прирученных скакуна с полным здоровьем, каждому — его лакомство для размножения, хотя бы один стоит, — и появится детёныш, который унаследует здоровье, скорость и окрас. Иногда с мутацией.'),
        ('&7Feed a baby a &5warped fungus&7 and it grows up &5tiny&7 - a mini mount only very small riders can use. A &ccrimson fungus&7 cancels it, if given before the baby grows up.',
         '&7Если дать детёнышу &5искажённый гриб&7, он вырастет &5крошечным&7 — на таком мини-скакуне прокатятся только очень маленькие всадники. &cБагровый гриб&7 отменяет эффект, если успеть до взросления.'),
        ('&8&oA pocket dragon. Science has gone too far.', '&8&oКарманный дракон. Наука зашла слишком далеко.')], ['mm.care']),

    # --- land
    Q('mm.land', [check('Onward!', 'Вперёд!')], [50], title=('&2&lOn Four Legs', '&2&lНа четырёх лапах'), icon=egg('direwolf'), deps=['mm.start'],
      subtitle=('&7Fast, sturdy and down to earth', '&7Быстрые, крепкие и приземлённые'),
      desc=[('&7Land mounts are the backbone of any expedition: quick to tame, hard to kill and happy to carry your loot.',
             '&7Наземные скакуны — основа любой экспедиции: их легко приручить, трудно убить, и они охотно таскают вашу добычу.')]),
    mount('mm.direwolf', 'direwolf', ['mm.land'], ('&fDire Wolf', '&fЛютоволк'),
          ('&7Hunts in packs in &eold growth taigas&7.', '&7Охотится стаями в &eстаровозрастной тайге&7.'),
          ('&7Tame: &ebone&7. Breed: any raw meat.', '&7Приручение: &eкость&7. Размножение: любое сырое мясо.'),
          [('&8&oA good boy. A very, very large good boy.', '&8&oХороший мальчик. Очень, очень большой хороший мальчик.')]),
    mount('mm.courierbird', 'courierbird', ['mm.land'], ('&fCourierbird', '&fПтица-курьер'),
          ('&7Runs around &ejungles&7 in small flocks and &cflees&7 from players - sneak up on it.', '&7Бегает небольшими стаями по &eджунглям&7 и &cубегает&7 от игроков — подкрадывайтесь.'),
          ('&7Tame: &esweet berries&7. Breed: sweet berries or melon slices.', '&7Приручение: &eсладкие ягоды&7. Размножение: сладкие ягоды или ломтики арбуза.')),
    mount('mm.ridinglizard', 'ridinglizard', ['mm.land'], ('&fRiding Lizard', '&fЕздовая ящерица'),
          ('&7Lives in &edeserts&7 and &cattacks on sight&7.', '&7Живёт в &eпустынях&7 и &cнападает при встрече&7.'),
          ('&7Tame: &eraw rabbit or chicken&7. Breed: rabbit, chicken, pumpkin or rotten flesh.', '&7Приручение: &eсырая крольчатина или курица&7. Размножение: крольчатина, курица, тыква или гнилая плоть.')),
    mount('mm.acencia', 'acencia', ['mm.land'], ('&fAcencia', '&fАсенсия'),
          ('&7A leopard-like cat of &esnowy taigas and groves&7. It &bclimbs walls&7, walks on powder snow and hides with camouflage.',
           '&7Похожая на леопарда кошка из &eснежной тайги и рощ&7. &bЛазает по стенам&7, ходит по рыхлому снегу и прячется с помощью маскировки.'),
          ('&7Tame: &eraw mutton or salmon&7. Breed: rabbit, chicken, mutton or salmon.', '&7Приручение: &eсырая баранина или лосось&7. Размножение: крольчатина, курица, баранина или лосось.')),
    mount('mm.geckotoa', 'geckotoalizard', ['mm.land'], ('&fGiant Geckotoa', '&fГигантский гекотоа'),
          ('&7Lives deep in &ecaves&7, anywhere in the Overworld. Its pack holds 9 slots - an underground pack mule.',
           '&7Живёт глубоко в &eпещерах&7 по всему Верхнему миру. Во вьюк влезает 9 ячеек — настоящий подземный мул.'),
          ('&7Tame and breed: &emelon, pumpkin or hay bale&7.', '&7Приручение и размножение: &eарбуз, тыква или сноп сена&7.')),
    mount('mm.nightmare', 'nightmare', ['mm.land'], ('&4Nightmare', '&4Кошмар'),
          ('&7A burning horse of the Nether: &ebasalt deltas&7 and &esoul sand valleys&7. &cHostile&7.', '&7Пылающий конь Незера: &eбазальтовые дельты&7 и &eдолины песка душ&7. &cВраждебен&7.'),
          ('&7Tame: &ebone, coal or charcoal&7 - only &c3%&7 per try. Breed: blaze rods or fire charges.', '&7Приручение: &eкость, уголь или древесный уголь&7 — всего &c3%&7 за попытку. Размножение: стержни ифрита или огненные шары.'),
          [('&8&oFeeding a horse coal. What could go wrong.', '&8&oКормить коня углём. Что может пойти не так.')], rewards=(300,)),

    # --- sky
    Q('mm.sky', [check('To the clouds!', 'К облакам!')], [50], title=('&b&lWings', '&b&lКрылья'), icon=egg('griffon'), deps=['mm.start'],
      subtitle=('&7The sky is no longer the limit', '&7Небо больше не предел'),
      desc=[('&7Six mounts can fly. They are harder to find - and absolutely worth it.', '&7Летать умеют шесть скакунов. Найти их сложнее — и это того стоит.')]),
    mount('mm.firebird', 'firebird', ['mm.sky'], ('&6&lFirebird', '&6&lЖар-птица'),
          ('&7The rarest bird of all: it can appear anywhere on the Overworld surface, but very seldom. Look for a trail of &6sparks&7 in the sky.',
           '&7Самая редкая птица: может появиться где угодно на поверхности Верхнего мира, но очень редко. Ищите в небе след из &6искр&7.'),
          ('&7Tame and breed: only &6golden apples&7, 10% per apple. Bring several.', '&7Приручение и размножение: только &6золотые яблоки&7, 10% за яблоко. Возьмите несколько.'),
          [('&7A tame firebird sheds a &eGleaming Feather&7 every 5-10 minutes.', '&7Прирученная жар-птица роняет &eсияющее перо&7 раз в 5–10 минут.')],
          rewards=(300, ('minecraft:golden_apple', 2)), shape='pentagon'),
    Q('mm.feather', [anyof(MM + 'firebird_feather', MM + 'firebird_feather2', MM + 'firebird_feather3', MM + 'firebird_feather4')], [150],
      title=('&eGleaming Feather', '&eСияющее перо'), icon=MM + 'firebird_feather', deps=['mm.firebird'],
      desc=[('&7Place it on the ground: it glows with light level &e15&7, has no hitbox and breaks in one hit. Its color matches the plumage of the bird that dropped it.',
             '&7Поставьте перо на землю: оно светит с уровнем &e15&7, сквозь него можно пройти, а ломается оно с одного удара. Цвет совпадает с оперением птицы, которая его уронила.'),
            ('&8&oThe fanciest torch in the world. Do not tell the torches.', '&8&oСамый роскошный факел в мире. Только факелам не говорите.')]),
    mount('mm.griffon', 'griffon', ['mm.sky'], ('&fGriffon', '&fГрифон'),
          ('&7Nests in the mountains: &ewindswept hills, snowy slopes and jagged peaks&7.', '&7Гнездится в горах: &eветреные холмы, снежные склоны и зубчатые пики&7.'),
          ('&7Tame and breed: &eraw rabbit or mutton&7.', '&7Приручение и размножение: &eсырая крольчатина или баранина&7.')),
    mount('mm.dragon', 'dragon', ['mm.sky'], ('&c&lDragon', '&c&lДракон'),
          ('&7Sleeps in &edeep caves&7 anywhere in the Overworld. &cHostile&7 and very strong. Its pack holds 9 slots.',
           '&7Спит в &eглубоких пещерах&7 по всему Верхнему миру. &cВраждебен&7 и очень силён. Во вьюк влезает 9 ячеек.'),
          ('&7Tame: &egold ingot, diamond or emerald&7 - &c5%&7 per try. Breed: golden carrot, golden apple or glistering melon.',
           '&7Приручение: &eзолотой слиток, алмаз или изумруд&7 — &c5%&7 за попытку. Размножение: золотая морковь, золотое яблоко или сверкающий арбуз.'),
          [('&8&oIt eats diamonds. Of course it does.', '&8&oОн ест алмазы. Ну конечно.')],
          rewards=(400, ('minecraft:gold_ingot', 8)), shape='pentagon'),
    mount('mm.moth', 'moth', ['mm.sky'], ('&fGiant Moth', '&fГигантский мотылёк'),
          ('&7Flutters through &edark forests&7 and flies straight to &etorches&7.', '&7Порхает в &eтёмных лесах&7 и летит прямо на &eфакелы&7.'),
          ('&7Tame: &eany flower or sugar&7. Breed: sugar, melon slices or glistering melon.', '&7Приручение: &eлюбой цветок или сахар&7. Размножение: сахар, ломтики арбуза или сверкающий арбуз.'),
          [('&8&oPut down a torch and wait. Works every time.', '&8&oПоставьте факел и ждите. Срабатывает всегда.')]),
    mount('mm.colelytra', 'colelytra', ['mm.sky'], ('&fColelytra', '&fКолелитра'),
          ('&7A flying beetle from &emushroom fields&7, roams in groups of three.', '&7Летающий жук с &eгрибных полей&7, держится тройками.'),
          ('&7Tame: &eflowers or mushrooms&7. Breed: mushrooms.', '&7Приручение: &eцветы или грибы&7. Размножение: грибы.')),
    mount('mm.netherbat', 'netherbat', ['mm.sky'], ('&5Nether Bat', '&5Незерская летучая мышь'),
          ('&7Hangs around &ecrimson and warped forests&7 in the Nether. &cHostile&7.', '&7Обитает в &eбагровых и искажённых лесах&7 Незера. &cВраждебна&7.'),
          ('&7Tame: &eraw porkchop&7. Breed: porkchop, apple or rotten flesh.', '&7Приручение: &eсырая свинина&7. Размножение: свинина, яблоко или гнилая плоть.')),

    # --- sea
    Q('mm.sea', [check('Dive in!', 'Ныряем!')], [50], title=('&3&lDeep Water', '&3&lГлубокие воды'), icon=egg('archelon'), deps=['mm.start'],
      subtitle=('&7Mounts that never need a boat', '&7Скакуны, которым не нужна лодка'),
      desc=[('&7Two mounts live in the ocean. Press Jump while swimming to dash.', '&7Два скакуна живут в океане. Нажмите прыжок под водой, чтобы сделать рывок.')]),
    mount('mm.archelon', 'archelon', ['mm.sea'], ('&3Archelon', '&3Архелон'),
          ('&7A giant sea turtle of &edeep lukewarm oceans&7. Very rare. Its pack holds &e10&7 slots - the biggest of all.',
           '&7Гигантская морская черепаха из &eглубоких тёплых океанов&7. Очень редкая. Во вьюк влезает &e10&7 ячеек — больше, чем у всех.'),
          ('&7Tame and breed: &eraw cod or salmon&7.', '&7Приручение и размножение: &eсырая треска или лосось&7.'), rewards=(250,)),
    mount('mm.nudibranch', 'nudibranch', ['mm.sea'], ('&dGiant Nudibranch', '&dГигантский голожаберник'),
          ('&7Crawls over &ecoral reefs&7 in warm oceans.', '&7Ползает по &eкоралловым рифам&7 в тёплых океанах.'),
          ('&7Tame: &eseagrass&7. Breed: kelp.', '&7Приручение: &eморская трава&7. Размножение: ламинария.'),
          [('&8&oA sea slug you can ride. The ocean is weird.', '&8&oМорской слизень, на котором можно ездить. Океан — странное место.')]),

    Q('mm.master', [check('Every stall is full', 'Все стойла заняты')], [800, ('minecraft:golden_apple', 4)], shape='gear',
      title=('&6&lStable Master', '&6&lКонюший'), icon=MM + 'summoning_staff', deps=['mm.dragon', 'mm.firebird'],
      desc=[('&7You have met both the dragon and the firebird. Tame them, build them a proper stable - and you will never walk again.',
             '&7Вы встретили и дракона, и жар-птицу. Приручите их, постройте им настоящую конюшню — и больше никогда не придётся ходить пешком.')]),
]

night = [
    Q('ns.start', [check('Look up', 'Взглянуть вверх')], [50], icon='minecraft:clock', shape='hexagon',
      title=('&9&lNight Sky', '&9&lНочное небо'), subtitle=('&7Not every night is the same', '&7Не все ночи одинаковы'),
      desc=[('&7Some nights the moon changes color - and the world changes with it. A message at dusk tells you which moon is rising, another one at dawn says it has set.',
             '&7В некоторые ночи луна меняет цвет — а вместе с ней меняется и мир. Сообщение на закате подскажет, какая луна восходит, а на рассвете — что она зашла.'),
            ('&7Lunar events happen only under a &eclear sky&7: if it rains at dusk, the night stays normal.',
             '&7Лунные события бывают только при &eясном небе&7: если на закате идёт дождь, ночь будет обычной.')]),
    info('ns.calendar', ('&eLunar Calendar', '&eЛунный календарь'), [
        ('&7Blood, Blue and Harvest Moons can rise on any night, but no sooner than 4 nights after the previous one of the same kind. There are always at least 3 normal nights between any two events.',
         '&7Кровавая, голубая и урожайная луны могут взойти в любую ночь, но не раньше чем через 4 ночи после предыдущей такой же. Между любыми двумя событиями всегда минимум 3 обычные ночи.'),
        ('&7The four &esupermoons&7 are rarer: only on a &efull moon&7 and at least 20 nights apart.',
         '&7Четыре &eсуперлуния&7 случаются реже: только в &eполнолуние&7 и не чаще раза в 20 ночей.'),
        ('&7With cheats enabled, &e/ec lunarForecast&7 shows the upcoming events.', '&7Если включены читы, &e/ec lunarForecast&7 покажет ближайшие события.'),
        ('&8&oAstronomer\'s rule: if the moon looks bigger than your house, something is up.', '&8&oПравило астронома: если луна кажется больше вашего дома — что-то затевается.')], ['ns.start']),

    Q('ns.blood', [kill('minecraft:zombie', 'Fight back: zombies', 'Дать отпор: зомби', 10)], [150], icon='minecraft:redstone',
      title=('&c&lBlood Moon', '&c&lКровавая луна'), deps=['ns.start'], subtitle=('&7Lock the doors', '&7Заприте двери'),
      desc=[('&7The sky turns red. Monsters spawn &c2.25 times&7 as often, right on the surface and much closer to you, and you &ccannot sleep&7.',
             '&7Небо краснеет. Монстры появляются в &c2,25 раза&7 чаще, прямо на поверхности и гораздо ближе к вам, а &cспать нельзя&7.'),
            ('&7Villages have a 50% chance of a &czombie siege&7 that night.', '&7С вероятностью 50% на деревни в эту ночь нападут &cорды зомби&7.'),
            ('&7Stay inside, or grab a sword - it is a lot of experience.', '&7Сидите дома — или берите меч: опыта будет много.')]),
    info('ns.defense', ('&6Before Nightfall', '&6До наступления темноты'), [
        ('&7Walls around the farm, a lit perimeter, iron doors that zombies cannot break. A bed is useless tonight.',
         '&7Стены вокруг фермы, освещённый периметр, железные двери, которые зомби не выломают. Кровать сегодня бесполезна.'),
        ('&7Villagers: lock them in their houses or wall in the village. Nobody likes a siege.', '&7Жителей заприте в домах или обнесите деревню стеной. Осаду никто не любит.')], ['ns.blood']),
    Q('ns.super_blood', [kill('minecraft:zombie', 'Survive: zombies', 'Выжить: зомби', 30)], [400], icon='minecraft:redstone_block', shape='pentagon',
      title=('&4&lBlood Supermoon', '&4&lКровавое суперлуние'), deps=['ns.blood'],
      desc=[('&7A huge red moon. Monsters spawn &c4.5 times&7 as often and even closer, and every village is &cbesieged&7.',
             '&7Огромная красная луна. Монстры появляются в &c4,5 раза&7 чаще и ещё ближе, а каждая деревня &cподвергается осаде&7.'),
            ('&8&oThis is fine. Everything is fine.', '&8&oВсё нормально. Всё в полном порядке.')]),

    Q('ns.blue', [check('Lucky night!', 'Счастливая ночь!')], [150], icon='minecraft:lapis_lazuli',
      title=('&9&lBlue Moon', '&9&lГолубая луна'), deps=['ns.start'], subtitle=('&7Fortune smiles tonight', '&7Сегодня удача на вашей стороне'),
      desc=[('&7Everyone gets &aLuck&7, experience is &adoubled&7, the enchanting table and anvil cost &ahalf&7 the levels, and beacons reach &a1.5 times&7 farther.',
             '&7Все получают эффект &aудачи&7, опыта даётся &aвдвое больше&7, зачаровальный стол и наковальня берут &aвдвое меньше&7 уровней, а маяки бьют в &a1,5 раза&7 дальше.')]),
    info('ns.treasure', ('&eTreasure Night', '&eНочь сокровищ'), [
        ('&7Luck adds bonus rolls to many structure chests: dungeons, mineshafts, temples, shipwrecks, strongholds, ruined portals, outposts and mansions. A chest opened for the first time under a Blue Moon gets an extra roll - diamonds, iron, gold, enchanted books.',
         '&7Удача добавляет бонусные броски в сундуки многих строений: подземелий, шахт, храмов, кораблекрушений, крепостей, разрушенных порталов, аванпостов и особняков. Сундук, впервые открытый под голубой луной, получает дополнительный бросок — алмазы, железо, золото, зачарованные книги.'),
        ('&7Found a dungeon in the daytime? Leave the chests closed until a lucky night.', '&7Нашли подземелье днём? Не открывайте сундуки до счастливой ночи.')], ['ns.blue']),
    Q('ns.enchant', [item('minecraft:enchanted_book')], [100], title=('Half-Price Magic', 'Магия за полцены'), icon='minecraft:enchanting_table', deps=['ns.blue'],
      desc=[('&7Enchanting and anvil repairs at half the level cost - the night to finish your best gear. Just mind the &e6 enchantment&7 limit per item.',
             '&7Зачарование и ремонт на наковальне за половину уровней — та самая ночь, чтобы доделать лучшее снаряжение. Только помните про лимит в &e6 зачарований&7 на предмет.')]),
    Q('ns.super_blue', [check('I feel very lucky', 'Чувствую большую удачу')], [400], icon='minecraft:lapis_block', shape='pentagon',
      title=('&b&lBlue Supermoon', '&b&lГолубое суперлуние'), deps=['ns.blue'],
      desc=[('&7Luck V: &afive&7 extra rolls in those structure chests. Experience x4, enchanting and anvils at a quarter of the cost, beacons twice the range.',
             '&7Удача V: &aпять&7 дополнительных бросков в сундуках строений. Опыт x4, зачарование и наковальня — за четверть цены, маяки — вдвое дальше.'),
            ('&8&oThe best night of the year. Do not waste it sleeping.', '&8&oЛучшая ночь в году. Не проспите её.')]),

    Q('ns.harvest', [item('minecraft:wheat', 64)], [150], icon='minecraft:wheat',
      title=('&6&lHarvest Moon', '&6&lУрожайная луна'), deps=['ns.start'], subtitle=('&7Fields of gold', '&7Золотые поля'),
      desc=[('&7Crops harvested tonight drop &edouble&7. It works for every crop in the common crop tags - vanilla, Croptopia, Farmer\'s Delight and more.',
             '&7Урожай, собранный этой ночью, выпадает в &eдвойном&7 размере. Работает для всех культур из общих тегов — ванильных, Croptopia, Farmer\'s Delight и других.'),
            ('&7Ripe fields waiting for tonight? Harvest after dusk.', '&7Поля созрели и ждут ночи? Собирайте после заката.')]),
    Q('ns.super_harvest', [item('minecraft:hay_block', 32)], [400], icon='minecraft:hay_block', shape='pentagon',
      title=('&e&lHarvest Supermoon', '&e&lУрожайное суперлуние'), deps=['ns.harvest'],
      desc=[('&7Crops drop &efour times&7 as much. Plant everything you have a full moon in advance.', '&7Урожай выпадает &eвчетверо&7. Засейте всё, что есть, заранее — к полнолунию.'),
            ('&8&oThe barn is not big enough. It never is.', '&8&oАмбар маловат. Он всегда маловат.')]),

    Q('ns.super', [item('minecraft:slime_ball', 16)], [200], icon='minecraft:slime_ball',
      title=('&a&lSupermoon', '&a&lСуперлуние'), deps=['ns.start'], subtitle=('&7It is raining slimes', '&7Пошёл дождь из слизней'),
      desc=[('&7A huge pale moon. Slimes spawn &aeverywhere&7 tonight, not just in swamps and slime chunks.',
             '&7Огромная бледная луна. Этой ночью слизни появляются &aповсюду&7, а не только на болотах и в чанках слизней.'),
            ('&7Bring a sword with Looting and come back with a stack of slimeballs - for sticky pistons, leads and more.',
             '&7Возьмите меч с «Добычей» и возвращайтесь со стаком слизи — для липких поршней, поводков и не только.')]),
]

notes = [
    Q('sn.start', [check('Read the notes', 'Прочитать записки')], [50], icon='yigd:grave', shape='hexagon',
      title=('&e&lSurvivor\'s Notes', '&e&lЗаписки выжившего'), subtitle=('&7What nobody tells you until it is too late', '&7То, что обычно узнают слишком поздно'),
      desc=[('&7A few rules of this world that are easy to miss: what happens when you die, why your sword will not take a seventh enchantment, and who waits deep under the desert.',
             '&7Несколько правил этого мира, которые легко упустить: что происходит после смерти, почему меч не принимает седьмое зачарование и кто ждёт глубоко под пустыней.')]),
    info('sn.graves', ('&c&lDeath and Graves', '&c&lСмерть и могилы'), [
        ('&7When you die, a &egrave&7 appears where you fell and keeps all your items. The chat tells you its coordinates.',
         '&7Когда вы умираете, на месте гибели появляется &eмогила&7 со всеми вашими вещами. Её координаты придут в чат.'),
        ('&7Right-click the grave to take everything back - straight into your inventory. Graves never disappear on their own.',
         '&7Нажмите ПКМ по могиле, чтобы забрать всё обратно — вещи сразу попадут в инвентарь. Сами могилы никогда не исчезают.'),
        ('&7Your &aexperience is kept&7 on death - only items go into the grave.', '&7&aОпыт сохраняется&7 после смерти — в могилу попадают только вещи.'),
        ('&cOther players can rob your grave one hour after your death.', '&cДругие игроки могут разграбить вашу могилу через час после смерти.')], ['sn.start'],
        subtitle=('&7Rest in pieces', '&7Покойтесь в инвентаре')),
    Q('sn.waypoint', [check('Coordinates noted', 'Координаты записаны')], [75], icon='minecraft:compass', title=('Grave Run', 'Забег за могилой'), deps=['sn.graves'],
      desc=[('&7Died far from home? Open the map (&eM&7), put a waypoint on the coordinates from the chat, grab spare gear and go.',
             '&7Умерли далеко от дома? Откройте карту (&eM&7), поставьте метку по координатам из чата, возьмите запасное снаряжение и вперёд.'),
            ('&8&oThe zombie that got you is probably still there. Bring a friend.', '&8&oЗомби, который вас уложил, скорее всего, всё ещё там. Возьмите друга.')]),
    info('sn.limit', ('&5&lEnchantment Limit', '&5&lЛимит зачарований'), [
        ('&7Every item can hold at most &e6 enchantments&7. Some special Prominence gear can hold &e8&7 or even &e10&7.',
         '&7На любом предмете может быть не больше &e6 зачарований&7. Некоторое особое снаряжение Prominence вмещает &e8&7 или даже &e10&7.'),
        ('&7Curses take a slot too. When an item is full, the enchanting table and anvil cannot add anything else - so do not waste slots on weak enchantments.',
         '&7Проклятия тоже занимают место. Когда предмет заполнен, зачаровальный стол и наковальня больше ничего не добавят — не тратьте ячейки на слабые чары.'),
        ('&8&oSeven enchantments? In this economy?', '&8&oСемь зачарований? При нынешних-то ценах?')], ['sn.start'],
        subtitle=('&7Six is the magic number', '&7Шесть — магическое число')),
    # Anvil Repairing (Darkhax) and the Prominence_qol_recipes datapack (recipes_pack.py)
    Q('sn.anvil', [check('Got it', 'Понятно')], [50], icon='minecraft:chipped_anvil', deps=['sn.start'],
      title=('&7&lAnvil Repair', '&7&lПочинка наковальни'), subtitle=('&7Two ingots instead of thirty-one', '&7Два слитка вместо тридцати одного'),
      desc=[('&7A chipped or damaged anvil does not have to be replaced: right-click it with an &eiron ingot&7. Each ingot removes one stage of wear: damaged - chipped - as good as new.',
             '&7Треснувшую или повреждённую наковальню не нужно менять: нажмите по ней ПКМ &eжелезным слитком&7. Каждый слиток убирает одну стадию износа: повреждённая — треснувшая — как новая.'),
            ('&8&oWho repairs the repairer? You do.', '&8&oКто чинит чинящего? Вы.')]),
    Q('sn.leather', [check('Got it', 'Понятно')], [50], icon='minecraft:leather', deps=['sn.start'],
      title=('&6Leather from Rotten Flesh', '&6Кожа из гнилой плоти'), subtitle=('&7Zombies are a renewable resource', '&7Зомби — возобновляемый ресурс'),
      desc=[('&7Put rotten flesh into a &efurnace&7 (10 s) or a &esmoker&7 (5 s) and it comes out as &eleather&7 - for books, item frames, saddles and armor. No cows required.',
             '&7Положите гнилую плоть в &eпечь&7 (10 с) или &eкоптильню&7 (5 с) — получится &eкожа&7 для книг, рамок, сёдел и брони. Коровы не нужны.'),
            ('&8&oDo not ask what the smoker does to it. Just do not.', '&8&oНе спрашивайте, что с ней делает коптильня. Просто не надо.')]),
    Q('sn.trials', [{'type': 'structure', 'structure': 'ancient_trials:dungeon_trial', 'title': t('Find the Ancient Trials', 'Найти Древние испытания')}], [300],
      title=('&6&lAncient Trials', '&6&lДревние испытания'), icon=RB + 'poster_jugg', deps=['sn.start'], subtitle=('&7Wanted: dead, not alive', '&7Разыскиваются: живыми не брать'),
      desc=[('&7Deep under the &edeserts&7, around Y -48, lies a buried dungeon guarded by the &cForsaken&7 - warriors, rogues, fire mages, mercenaries and templars.',
             '&7Глубоко под &eпустынями&7, примерно на Y -48, скрыто подземелье, которое охраняют &cОтверженные&7 — воины, разбойники, маги огня, наёмники и храмовники.'),
            ('&7Lesser ones come in numbers. The greater ones are bosses with hundreds of health points.', '&7Малые приходят толпой. Старшие — настоящие боссы с сотнями единиц здоровья.')]),
    Q('sn.lesser', [kill(RB + 'minor_juggernaut', 'Lesser Juggernaut', 'Малый джаггернаут'), kill(RB + 'minor_mercenary', 'Lesser Mercenary', 'Малый наёмник'),
                    kill(RB + 'minor_trickster', 'Lesser Rogue', 'Малый разбойник'), kill(RB + 'minor_archmage_fire', 'Lesser Fire Mage', 'Малый маг огня'),
                    kill(RB + 'minor_templar', 'Lesser Templar', 'Малый храмовник')], [400],
      title=('&eThe Lesser Forsaken', '&eМалые Отверженные'), icon=RB + 'poster_merc', deps=['sn.trials'],
      desc=[('&7Defeat one of each lesser kind. Their names change, their manners do not.', '&7Победите по одному малому каждого вида. Имена у них меняются, манеры — нет.')]),
    Q('sn.juggernaut', [kill(RB + 'juggernaut', 'Forsaken Juggernaut', 'Отверженный джаггернаут')], [600], shape='pentagon',
      title=('&cForsaken Juggernaut', '&cОтверженный джаггернаут'), icon=RB + 'poster_jugg', deps=['sn.lesser'],
      desc=[('&7677 health, 20 armor, and he barely flinches from knockback. Bring your strongest weapon and plenty of food.',
             '&7677 здоровья, 20 брони, и отбросить его почти невозможно. Берите самое сильное оружие и побольше еды.')]),
    Q('sn.mercenary', [kill(RB + 'mercenary', 'Forsaken Mercenary', 'Отверженный наёмник')], [500], shape='pentagon',
      title=('&cForsaken Mercenary', '&cОтверженный наёмник'), icon=RB + 'poster_merc', deps=['sn.lesser'],
      desc=[('&7514 health and 14 armor. A professional - he fights for money, and you are not paying.', '&7514 здоровья и 14 брони. Профессионал: воюет за деньги, а вы ему не платите.')]),
    Q('sn.rogue', [kill(RB + 'trickster', 'Forsaken Rogue', 'Отверженный разбойник')], [500], shape='pentagon',
      title=('&cForsaken Rogue', '&cОтверженный разбойник'), icon=RB + 'poster_rogue', deps=['sn.lesser'],
      desc=[('&7Only 349 health, but very fast and dodges most attacks. Area damage and patience help.', '&7Всего 349 здоровья, зато очень быстр и уклоняется от большинства атак. Помогут урон по площади и терпение.')]),
    Q('sn.templar', [kill(RB + 'templar', 'Forsaken Templar', 'Отверженный храмовник')], [500], shape='pentagon',
      title=('&cForsaken Templar', '&cОтверженный храмовник'), icon=RB + 'poster_templar', deps=['sn.lesser'],
      desc=[('&7436 health, 16 armor - and he heals himself and his allies. Take him out first.', '&7436 здоровья, 16 брони — и он лечит себя и союзников. Убейте его первым.')]),
    Q('sn.mage', [kill(RB + 'archmage_fire', 'Forsaken Fire Mage', 'Отверженный маг огня')], [500], shape='pentagon',
      title=('&cForsaken Fire Mage', '&cОтверженный маг огня'), icon=RB + 'poster_mage', deps=['sn.lesser'],
      desc=[('&7Fragile, but burns everything around. Fire resistance potions turn this fight into a walk.', '&7Хрупкий, но сжигает всё вокруг. Зелье огнестойкости превращает этот бой в прогулку.')]),
    # 4.1.11: the RPG Minibosses fork drops no Lavos' Horn any more (lavosHornDropChance* = 0); same quest id, a kill task instead
    Q('sn.horn', [kill(RB + 'minor_mercenary', 'Lesser Mercenary', 'Малый наёмник', 8)], [300], title=('&6Mercenary Hunt', '&6Охота на наёмников'), icon=RB + 'lavos_horn', deps=['sn.lesser'],
      desc=[("&7The Forsaken no longer drop Lavos' Horn (Prominence 4.1.11), so the trophy is the hunt itself: defeat &e8 Lesser Mercenaries&7. In the old days one Forsaken in eight carried a horn.",
             '&7Отверженные больше не роняют Рог Лавоса (Prominence 4.1.11), поэтому трофей теперь — сама охота: победите &e8 малых наёмников&7. Раньше рог был у каждого восьмого Отверженного.')]),
]

chapter('mythic_mounts', EXPLORATION, 7, MM + 'summoning_staff', ('&6 Mythic Mounts', '&6 Мифические скакуны'), mounts, layout={'r1': 3.6},
        deco=deco((MM + 'textures/gui/book/griffon.png', 2.4), (MM + 'textures/block/firebird_mount_feather.png', 1.6)))
chapter('night_sky', TUTORIALS, 6, 'minecraft:clock', ('&9 Night Sky', '&9 Ночное небо'), night, layout={'r1': 3.2},
        deco=deco(('minecraft:textures/item/clock_00.png', 1.8)))
chapter('survivor_notes', TUTORIALS, 7, 'yigd:grave', ('&e Survivor\'s Notes', '&e Записки выжившего'), notes, layout={'r1': 3.2})

save('cl_quests_adv.json')
print('quests', len(mounts) + len(night) + len(notes), 'strings', len(cl))
