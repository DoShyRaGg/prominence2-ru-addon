# Tutorial chapters for mods that had no quests: Supplementaries + Amendments, Farmer's Delight, HerbalBrews,
# Brewery, Vinery, camping and leisure mods (group "Crafts and Comfort"), Create: New Age (Tech) and
# Friends and Foes + Naturalist + Villagers Plus (Exploration). English->Russian pairs go to cl_quests_craft.json.
# Quests are written as a tree (first dependency = parent); quest_lib.radial() lays them out.
# usage (from minecraft/): python -X utf8 ru_translation_tools/craft_quests.py, then quests.py and build.py (README steps 3 and 6).
import glob, os, re, zipfile
from quest_lib import *

TECH = '49D52BD6447C5CC0'
EXPLORATION = '3E586F2160161EEA'
CREATE_CASING = '05BFBACBB2337231'  # create.snbt: andesite alloy + casing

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
    return [i for i in imgs if i[0] in textures]


# ---------------------------------------------------------------- group: Crafts and Comfort (after Exploration)
GROUP = nid('group.crafts')
gf = os.path.join(QDIR, 'chapter_groups.snbt')
g = open(gf, encoding='utf8').read()
g = re.sub(r'\t\t\{ id: "[89A-F][0-9A-F]{15}", title: "[^"]*" \}\n', '', g)  # a group id FTB can't parse
# drop copies of this group under another id (FTB re-issued one when it could not read the old id)
TITLE_KEY = 'prominence.quest.' + __import__('hashlib').md5('&6Crafts and Comfort'.encode()).hexdigest()[:12]
g = re.sub(r'\t\t\{ id: "(?!%s)\w+", title: "(?:&6Crafts and Comfort|\{%s\})" \}\n' % (GROUP, TITLE_KEY), '', g)
if GROUP not in g:
    g = re.sub(r'(\t\t\{ id: "%s", title: "[^"]*" \}\n)' % EXPLORATION,
               lambda m: m.group(1) + '\t\t{ id: "%s", title: "%s" }\n' % (GROUP, t('&6Crafts and Comfort', '&6Ремёсла и уют')), g)
    assert GROUP in g
else:
    t('&6Crafts and Comfort', '&6Ремёсла и уют')
open(gf, 'w', encoding='utf8', newline='\n').write(g)

# ================================================================ Supplementaries + Amendments
SP = 'supplementaries:'
AM = 'amendments:'
supp = [
    Q('sp.start', [check('Show me everything', 'Покажи всё')], [50], icon=SP + 'jar',
      title=('&e&lOdds and Ends', '&e&lВсякая всячина'), subtitle=('&7Supplementaries and Amendments', '&7Supplementaries и Amendments'),
      desc=[('&7Supplementaries is a huge box of small useful things: storage, ropes, redstone gadgets, throwables and decor. Amendments improves vanilla blocks.',
             '&7Supplementaries — огромная коробка мелочей: хранилища, верёвки, редстоун-устройства, метательное и декор. Amendments улучшает ванильные блоки.'),
            ('&7Every branch is optional: pick what you like. Most items here are cheap and useful from the very first day.',
             '&7Все ветки необязательны: выбирайте, что нравится. Большинство вещей здесь дешёвые и полезны с первого дня.'),
            ('&8&oWarning: may cause sudden urges to redecorate the base.', '&8&oОсторожно: может вызвать внезапное желание переделать базу.')]),
    # storage
    Q('sp.jar', [item(SP + 'jar')], [75], title=('&e&lStorage: &fJar', '&e&lХранение: &fбанка'), deps=['sp.start'], subtitle=('&7Liquids, cookies, critters', '&7Жидкости, печенье, живность'),
      desc=[('&7A jar holds liquids (water, lava, honey, milk, potions, soups), cookies and other small items, and shows what is inside.',
             '&7В банке хранятся жидкости (вода, лава, мёд, молоко, зелья, супы), печенье и другие мелочи, и видно, что внутри.'),
            ('&7It can also carry small creatures: catch fish, slimes or bees and take them home.', '&7В ней можно носить мелких существ: поймайте рыбу, слизня или пчелу и унесите домой.'),
            ('&8&oA bee in a jar is a pet. Two bees in a jar is a mistake.', '&8&oПчела в банке — питомец. Две пчелы в банке — ошибка.')]),
    Q('sp.sack', [item(SP + 'sack')], [75], title=('Sack', 'Мешок'), deps=['sp.jar'],
      desc=[('&7A portable bag you can place and open. Carrying several full sacks slows you down - your back is not made of iron.',
             '&7Переносной мешок, который можно поставить и открыть. Несколько полных мешков в инвентаре замедляют — спина у вас не железная.')]),
    Q('sp.safe', [item(SP + 'safe')], [100], title=('Safe', 'Сейф'), deps=['sp.sack'],
      desc=[('&7Only the owner can open a safe, and it keeps its contents when picked up. Explosions do not bother it.',
             '&7Сейф открывает только владелец, и при снятии он сохраняет содержимое. Взрывы ему нипочём.')]),
    Q('sp.key', [anyof(SP + 'key', SP + 'lock_block')], [75], title=('Lock and Key', 'Замок и ключ'), icon=SP + 'key', deps=['sp.safe'],
      desc=[('&7Name a key on an anvil, then use it on a lock block, door or safe. From now on only that key opens it.',
             '&7Назовите ключ на наковальне и примените его к замку, двери или сейфу. Теперь открыть их можно только этим ключом.')]),
    Q('sp.shelf', [anyof(SP + 'item_shelf', SP + 'pedestal', SP + 'hat_stand', SP + 'notice_board')], [50], title=('Show It Off', 'Похвастаться'), icon=SP + 'item_shelf', deps=['sp.jar'],
      desc=[('&7Item shelves and pedestals display items, the hat stand wears your armor, the notice board shows a written book or a map.',
             '&7Полки и пьедесталы выставляют предметы, стойка для шляп носит вашу броню, доска объявлений показывает книгу или карту.')]),
    Q('sp.cage', [item(SP + 'cage')], [75], title=('Cage', 'Клетка'), deps=['sp.jar'],
      desc=[('&7Catch a baby animal or a small mob in a cage and carry it anywhere. Moving a cat to the new base has never been easier.',
             '&7Поймайте детёныша или небольшого моба в клетку и несите куда угодно. Перевезти кошку на новую базу ещё никогда не было так просто.')]),
    Q('sp.lunch', [item(SP + 'lunch_basket')], [50], title=('Lunch Basket', 'Корзинка для пикника'), deps=['sp.jar'],
      desc=[('&7Fill it with food and eat straight from the basket - one slot in the hotbar for the whole picnic.',
             '&7Наполните её едой и ешьте прямо из корзинки: одна ячейка панели на весь пикник.')]),
    # ropes
    Q('sp.rope', [item(SP + 'rope')], [75], title=('&e&lRopes: &fRope', '&e&lВерёвки: &fверёвка'), deps=['sp.start'], subtitle=('&7Up, down and across', '&7Вверх, вниз и поперёк'),
      desc=[('&7Rope is a ladder you can lower from above: right-click a hanging rope with more rope to extend it down. Climb it like a ladder.',
             '&7Верёвка — это лестница, которую можно спустить сверху: нажмите ПКМ верёвкой по висящей верёвке, чтобы удлинить её вниз. Лазать по ней можно как по лестнице.'),
            ('&7Tied to a fence post it makes a handrail; crops like flax and tomatoes climb it.', '&7Привязанная к столбу забора, она становится перилами; по ней вьются лён и томаты.')]),
    Q('sp.pulley', [item(SP + 'pulley_block')], [100], title=('Pulley', 'Блок с лебёдкой'), deps=['sp.rope'],
      desc=[('&7Fill the pulley with rope or chain and turn it - with a &eCrank&7, a turn table or Create rotation. It lowers and raises the rope and whatever hangs on the end.',
             '&7Заправьте блок верёвкой или цепью и крутите — &eрукояткой&7, поворотным столом или вращением Create. Он опускает и поднимает верёвку и то, что на конце.'),
            ('&8&oA working elevator, no redstone degree required.', '&8&oРабочий лифт без диплома по редстоуну.')]),
    Q('sp.crank', [item(SP + 'crank')], [50], title=('Crank', 'Рукоятка'), deps=['sp.pulley'],
      desc=[('&7Turn the crank by hand to spin the pulley next to it. Sneak to turn it the other way.', '&7Крутите рукоятку вручную, чтобы вращать блок с лебёдкой рядом. С зажатым Shift — в обратную сторону.')]),
    Q('sp.rope_arrow', [item(SP + 'rope_arrow')], [75], title=('Rope Arrow', 'Стрела с верёвкой'), deps=['sp.rope'],
      desc=[('&7Shoot it at a wall or ceiling and a rope unrolls from where it hits. Keep one in the quiver for emergency climbs.',
             '&7Выстрелите в стену или потолок — из места попадания размотается верёвка. Держите одну в колчане на случай срочного подъёма.')]),
    # redstone
    info('sp.redstone', ('&c&lRedstone Gadgets', '&c&lРедстоун-устройства'), [
        ('&7Supplementaries has a whole set of small redstone helpers. Each one does a single job and does it well.',
         '&7В Supplementaries есть целый набор маленьких редстоун-помощников. Каждый делает одну работу и делает её хорошо.'),
        ('&7They are all on this branch - collect the ones you need.', '&7Все они на этой ветке — соберите нужные.')], ['sp.start'], subtitle=('&7Small helpers, big contraptions', '&7Маленькие помощники больших механизмов')),
    Q('sp.faucet', [item(SP + 'faucet')], [50], title=('Faucet', 'Кран'), deps=['sp.redstone'],
      desc=[('&7Place a faucet on a jar, barrel, cauldron or beehive and open it: it pours liquid into a bottle or the block below. On a container it drops the items out one by one.',
             '&7Поставьте кран на банку, бочку, котёл или улей и откройте: он нальёт жидкость в бутылку или блок снизу. На контейнере он выдаёт предметы по одному.')]),
    Q('sp.turn_table', [item(SP + 'turn_table')], [50], title=('Turn Table', 'Поворотный стол'), deps=['sp.redstone'],
      desc=[('&7Powered by redstone, it rotates the block on top of it - and anyone standing there. Great for doors, displays and dizzy friends.',
             '&7При сигнале редстоуна поворачивает блок сверху — и того, кто на нём стоит. Подходит для дверей, витрин и укачанных друзей.')]),
    Q('sp.hourglass', [item(SP + 'hourglass')], [50], title=('Hourglass', 'Песочные часы'), deps=['sp.redstone'],
      desc=[('&7Fill it with sand, sugar, redstone or other powders. Flip it and it outputs a signal while the grains run down: a simple timer.',
             '&7Наполните песком, сахаром, редстоуном или другим порошком. Переверните — пока сыплется, он выдаёт сигнал. Простой таймер.')]),
    Q('sp.display', [item(SP + 'crystal_display')], [50], title=('Crystal Display', 'Кристальный дисплей'), deps=['sp.redstone'],
      desc=[('&7Shows the incoming signal strength as a number. Chain two for numbers up to 99.', '&7Показывает силу входящего сигнала числом. Соедините два — получите числа до 99.')]),
    Q('sp.bellows', [item(SP + 'bellows')], [50], title=('Bellows', 'Меха'), deps=['sp.redstone'],
      desc=[('&7Powered bellows blow entities and items away and fan flames. Point them at a furnace for a cosy smithy look.',
             '&7Меха под сигналом сдувают существ и предметы и раздувают пламя. Направьте их на печь — получится уютная кузня.')]),
    Q('sp.spring', [item(SP + 'spring_launcher')], [50], title=('Spring Launcher', 'Пружинная катапульта'), deps=['sp.redstone'],
      desc=[('&7A piston with a spring: it throws mobs and players into the air.', '&7Поршень с пружиной: подбрасывает мобов и игроков в воздух.'),
            ('&8&oPairs well with a Safety Net. Ask us how we know.', '&8&oХорошо сочетается со страховочной сеткой. Спросите, откуда мы знаем.')]),
    Q('sp.vane', [anyof(SP + 'wind_vane', SP + 'clock_block')], [50], title=('Weather and Time', 'Погода и время'), icon=SP + 'wind_vane', deps=['sp.redstone'],
      desc=[('&7The &eWind Vane&7 gives a stronger signal in rain and storms. The &eClock Block&7 shows the time and signals by the hour.',
             '&7&eФлюгер&7 даёт сигнал сильнее в дождь и грозу. &eЧасы-блок&7 показывают время и подают сигнал по часам.')]),
    Q('sp.speaker', [item(SP + 'speaker_block')], [50], title=('Speaker Block', 'Динамик'), deps=['sp.redstone'],
      desc=[('&7Write a message into the speaker; on a redstone signal it broadcasts it in chat to nearby players. Door bells, alarms, pranks.',
             '&7Впишите сообщение в динамик — по сигналу редстоуна он объявит его в чат игрокам рядом. Звонки, тревоги, розыгрыши.')]),
    # tools
    Q('sp.slingshot', [item(SP + 'slingshot')], [75], title=('&e&lTools: &fSlingshot', '&e&lИнструменты: &fрогатка'), deps=['sp.start'], subtitle=('&7Handy little things', '&7Полезные мелочи'),
      desc=[('&7The slingshot throws any item - and places blocks far away. Light a torch on the far side of the ravine without crossing it.',
             '&7Рогатка метает любой предмет и ставит блоки издалека. Поставьте факел на другой стороне ущелья, не переходя его.')]),
    Q('sp.quiver', [item(SP + 'quiver')], [100], title=('Quiver', 'Колчан'), deps=['sp.slingshot'],
      desc=[('&7The quiver holds several kinds of arrows. Press &e[&7 (or scroll while aiming) to choose which one you shoot.',
             '&7Колчан вмещает несколько видов стрел. Нажмите &e[&7 (или крутите колесо во время прицеливания), чтобы выбрать, какую выпустить.')]),
    Q('sp.flute', [item(SP + 'flute')], [75], title=('Flute', 'Флейта'), deps=['sp.slingshot'],
      desc=[('&7Right-click your tamed pet or horse with the flute to bind it. Play the flute and it comes running to you.',
             '&7Нажмите ПКМ флейтой по прирученному питомцу или лошади, чтобы привязать его. Сыграйте на флейте — и он прибежит.')]),
    Q('sp.soap', [item(SP + 'soap')], [75], title=('Soap', 'Мыло'), deps=['sp.slingshot'],
      desc=[('&7Soap washes dye off items and blocks, cleans dyed sheep and can be thrown. The &eBubble Blower&7 makes bubbles you can stand on.',
             '&7Мыло смывает краску с предметов и блоков, отмывает крашеных овец, его можно бросать. &eВыдуватель пузырей&7 делает пузыри, на которых можно стоять.')]),
    Q('sp.wrench', [item(SP + 'wrench')], [50], title=('Wrench', 'Гаечный ключ'), deps=['sp.slingshot'],
      desc=[('&7Rotates most blocks in place - stairs, logs, chests. Not to be confused with the Create wrench, though they get along.',
             '&7Поворачивает большинство блоков на месте: ступени, брёвна, сундуки. Не путать с ключом Create, хотя они ладят.')]),
    Q('sp.altimeter', [item(SP + 'altimeter')], [50], title=('Depth Meter', 'Высотомер'), deps=['sp.slingshot'],
      desc=[('&7Shows your current height. Handy when you dig down to a specific ore layer.', '&7Показывает текущую высоту. Удобно, когда копаете к нужному слою руды.')]),
    # boom
    Q('sp.bomb', [anyof(SP + 'bomb', SP + 'bomb_blue', SP + 'bomb_spiky')], [100], title=('&c&lBoom: &fBombs', '&c&lБабах: &fбомбы'), icon=SP + 'bomb', deps=['sp.start'],
      subtitle=('&7Handle with care', '&7Обращаться осторожно'),
      desc=[('&7Throwable bombs blow up a moment after landing. Spiky bombs shower fragments, the rare blue bomb is much stronger.',
             '&7Метательные бомбы взрываются через мгновение после падения. Шипастые разбрасывают осколки, редкая синяя бомба намного мощнее.'),
            ('&8&oThrow it away from yourself. We have to say it - somebody did not.', '&8&oБросайте от себя. Приходится уточнять: кое-кто не бросал.')]),
    Q('sp.cannon', [item(SP + 'cannon')], [200], shape='pentagon', title=('&cCannon', '&cПушка'), deps=['sp.bomb'],
      desc=[('&7Load the cannon with gunpowder and something to shoot - cannonballs, bombs, or just any item. Its screen sets the angle and the power.',
             '&7Зарядите пушку порохом и снарядом — ядром, бомбой или вообще любым предметом. В её окне настраиваются угол и мощность.'),
            ('&7There are even cannon boats. Yes, really.', '&7Есть даже лодки с пушкой. Да, правда.')]),
    Q('sp.confetti', [item(SP + 'confetti_popper')], [50], title=('&dParty Time', '&dВечеринка'), icon=SP + 'confetti_popper', deps=['sp.bomb'],
      desc=[('&7The confetti popper is the only explosive in this chapter that makes everyone happy.', '&7Хлопушка с конфетти — единственная взрывчатка в этой главе, которая всех радует.')]),
    # decor
    Q('sp.decor', [anyof(SP + 'flag_red', SP + 'globe', SP + 'sign_post_oak', SP + 'flower_box', SP + 'candle_holder', SP + 'doormat')],
      [75], title=('&e&lDecor: &fHome Sweet Home', '&e&lДекор: &fдом, милый дом'), icon=SP + 'globe', deps=['sp.start'], subtitle=('&7Flags, globes, sign posts', '&7Флаги, глобусы, указатели'),
      desc=[('&7Flags, globes, sign posts on fences, flower boxes on walls, candle holders and doormats with your own text.',
             '&7Флаги, глобусы, указатели на заборах, цветочные ящики на стенах, подсвечники и коврики с вашей надписью.')]),
    Q('sp.blackboard', [item(SP + 'blackboard')], [50], title=('Blackboard', 'Грифельная доска'), deps=['sp.decor'],
      desc=[('&7A canvas for pixel art: draw on it pixel by pixel with dyes. Sooner or later someone draws a creeper.',
             '&7Холст для пиксель-арта: рисуйте на нём красителями пиксель за пикселем. Рано или поздно кто-нибудь нарисует крипера.')]),
    Q('sp.planter', [item(SP + 'planter')], [50], title=('Planter', 'Кашпо'), deps=['sp.decor'],
      desc=[('&7Crops and flowers grow in a planter as if it were farmland - a farm on a balcony or a rooftop.', '&7В кашпо культуры и цветы растут как на грядке — ферма на балконе или на крыше.')]),
    Q('sp.present', [anyof(SP + 'present', SP + 'trapped_present')], [50], title=('Presents', 'Подарки'), icon=SP + 'present', deps=['sp.decor'],
      desc=[('&7Wrap an item in a present and write who it is for. A trapped present is for people you like a little less.',
             '&7Заверните предмет в подарок и подпишите, кому он. Подарок-ловушка — для тех, кого вы любите чуть меньше.')]),
    Q('sp.urn', [anyof(SP + 'urn', SP + 'ash', SP + 'antique_ink')], [50], title=('Ash and Antiquity', 'Пепел и старина'), icon=SP + 'urn', deps=['sp.decor'],
      desc=[('&7Burned blocks leave &eAsh&7. Urns in dungeons hide loot - and sometimes a surprise. &eAntique Ink&7 gives books, maps and signs an old-scroll look.',
             '&7Сгоревшие блоки оставляют &eпепел&7. Урны в подземельях скрывают добычу, а иногда и сюрприз. &eСтаринные чернила&7 придают книгам, картам и табличкам вид старого свитка.')]),
    # amendments
    info('am.start', ('&b&lAmendments', '&b&lAmendments'), [
        ('&7Amendments teaches old vanilla blocks new tricks. Nothing to craft - just try these on blocks you already have.',
         '&7Amendments учит старые ванильные блоки новым трюкам. Ничего крафтить не нужно — просто попробуйте это на привычных блоках.')], ['sp.start'],
        subtitle=('&7Vanilla, but better', '&7Ваниль, но лучше')),
    info('am.dye', ('Dye Cauldron', 'Котёл с красителем'), [
        ('&7Drop dyes into a water cauldron and mix colors, then dip wool, leather, beds or other dyeable items to color them in bulk.',
         '&7Добавьте красители в котёл с водой и смешайте цвета, затем окуните шерсть, кожу, кровати и другие окрашиваемые вещи — красьте оптом.')], ['am.start']),
    info('am.potion', ('Potion Cauldron', 'Котёл с зельями'), [
        ('&7Pour potions into a cauldron. Different potions in the same cauldron mix into a new one with combined effects.',
         '&7Вливайте зелья в котёл. Разные зелья в одном котле смешиваются в новое с объединёнными эффектами.')], ['am.start']),
    info('am.small', ('Small Things', 'Мелочи'), [
        ('&7- lanterns hang on walls;\n&7- skulls stack into piles and hold candles;\n&7- tools hang on tripwire hooks;\n&7- flower pots hang from chains and ropes;\n&7- carpets lie on stairs and slabs;\n&7- cakes stack and are eaten from any side.',
         '&7— фонари вешаются на стены;\n&7— черепа складываются в кучи и держат свечи;\n&7— инструменты вешаются на крюки растяжки;\n&7— цветочные горшки подвешиваются на цепи и верёвки;\n&7— ковры ложатся на ступени и плиты;\n&7— торты ставятся друг на друга и едятся с любой стороны.')], ['am.start']),
]

# ================================================================ Farmer's Delight + Expanded Delight
FD = 'farmersdelight:'
ED = 'expandeddelight:'
kitchen = [
    Q('fd.start', [check("Let's cook!", 'Готовим!')], [50], icon=FD + 'cooking_pot',
      title=("&6&lFarmer's Kitchen", '&6&lКухня фермера'), subtitle=('&7Cook like a chef, eat like a king', '&7Готовьте как шеф, ешьте как король'),
      desc=[("&7Farmer's Delight turns food into a craft: knives and cutting boards, a cooking pot, a stove, a skillet and whole feasts you put on the table.",
             "&7Farmer's Delight превращает еду в ремесло: ножи и разделочные доски, котелок, плита, сковорода и целые пиры, которые ставятся на стол."),
            ('&7Start with the &eknife&7, then get some &eheat&7 going for the pot. Expanded Delight adds juices, spices and cheese on top.',
             '&7Начните с &eножа&7, затем разведите &eогонь&7 для котелка. Expanded Delight добавляет сверху соки, специи и сыр.'),
            ('&8&oRaw potatoes are for the weak. And for the very hungry.', '&8&oСырая картошка — для слабых. И для очень голодных.')]),
    info('fd.effects', ('&dComfort and Nourishment', '&dУют и сытость'), [
        ('&7Proper meals give two important effects. &eComfort&7 helps you recover health; &eNourishment&7 keeps the hunger bar from dropping for a long time.',
         '&7Настоящие блюда дают два важных эффекта. &eУют&7 помогает восстанавливать здоровье, &eсытость&7 надолго не даёт шкале голода падать.'),
        ('&7The food tooltip shows which effect a dish gives and for how long. Big meals before a boss fight are a real strategy.',
         '&7В подсказке к еде видно, какой эффект даёт блюдо и как долго. Плотный обед перед боссом — настоящая стратегия.')], ['fd.start']),
    Q('fd.wild', [anyof(FD + 'cabbage', FD + 'tomato', FD + 'onion', FD + 'rice', FD + 'cabbage_seeds', FD + 'tomato_seeds')],
      [75], title=('Wild Crops', 'Дикие культуры'), icon=FD + 'cabbage', deps=['fd.start'],
      desc=[('&7Wild cabbages, tomatoes, onions, rice, potatoes, carrots and beetroots grow around the world. Break them for seeds.',
             '&7По миру растут дикие капуста, томаты, лук, рис, картофель, морковь и свёкла. Сломайте их, чтобы получить семена.'),
            ('&7Rice is planted in shallow water. Tomatoes climb: put a &erope&7 above the plant and the vine grows up it.',
             '&7Рис сажают в мелкую воду. Томаты вьются: повесьте над кустом &eверёвку&7, и стебель поползёт по ней вверх.'),
            ('&cSeasons matter:&7 check the seed tooltip before planting.', '&cСезоны важны:&7 перед посадкой загляните в подсказку к семенам.')]),
    Q('fd.gadgets', [anyof(FD + 'basket', FD + 'safety_net')], [75], title=('Farm Gadgets', 'Фермерские штуки'), icon=FD + 'basket', deps=['fd.wild'],
      desc=[('&7A &eBasket&7 sucks up items like a hopper but can face any direction - perfect under a harvesting machine.',
             '&7&eКорзина&7 собирает предметы, как воронка, но может смотреть в любую сторону — идеально под уборочной машиной.'),
            ('&7A &eSafety Net&7 cancels fall damage and bounces you back up.', '&7&eСтраховочная сетка&7 гасит урон от падения и подбрасывает обратно.')]),
    # knife branch
    Q('fd.knife', [anyof(FD + 'flint_knife', FD + 'iron_knife', FD + 'golden_knife', FD + 'diamond_knife', FD + 'netherite_knife',
                         'farmersknives:copper_knife_et', 'farmersknives:emerald_knife', 'farmersknives:amethyst_knife')],
      [75], title=('&e&lTools: &fKnife', '&e&lИнструменты: &fнож'), icon=FD + 'iron_knife', deps=['fd.start'], subtitle=('&7A knife for everything', '&7Нож на все случаи'),
      desc=[('&7The knife is the main kitchen tool. It cuts ingredients on a cutting board, and cutting tall grass or harvesting wheat with it gives &eStraw&7.',
             '&7Нож — главный кухонный инструмент. Им режут продукты на разделочной доске, а срезая им траву или пшеницу, можно получить &eсолому&7.'),
            ("&7Farmer's Knives adds knives from many of the pack's metals: bronze, manasteel, elementium and more. They all work the same, just sharper.",
             "&7Farmer's Knives добавляет ножи из многих металлов сборки: бронзы, манастали, элементиума и других. Работают одинаково, просто острее."),
            ("&8&oYes, you can fight with it. No, the chef doesn't approve.", '&8&oДа, им можно драться. Нет, шеф-повар этого не одобряет.')]),
    Q('fd.board', [item(FD + 'cutting_board')], [100, (FD + 'tree_bark', 4)], title=('Cutting Board', 'Разделочная доска'), deps=['fd.knife'],
      desc=[('&7Put an item on the board with right-click, then right-click it with a tool. A &eknife&7 cuts meat into cuts, cabbage into leaves, cakes and pies into slices.',
             '&7Положите предмет на доску (ПКМ), затем нажмите по нему ПКМ инструментом. &eНож&7 разделывает мясо на куски, капусту на листья, торты и пироги на кусочки.'),
            ('&7An &eaxe&7 strips logs and gives &eTree Bark&7 on top. Cinnamon logs from Expanded Delight give &eRaw Cinnamon&7 here.',
             '&7&eТопор&7 обтёсывает брёвна и вдобавок даёт &eкору&7. Коричные брёвна из Expanded Delight дают здесь &eсырую корицу&7.'),
            ('&aTip:&7 hover over an ingredient and press &eU&7 in EMI to see everything the board can do with it.',
             '&aСовет:&7 наведите курсор на продукт и нажмите &eU&7 в EMI, чтобы увидеть всё, что с ним делает доска.')]),
    Q('fd.pie', [anyof(FD + 'apple_pie', FD + 'chocolate_pie', FD + 'sweet_berry_cheesecake')], [75], title=('A Slice of Pie', 'Кусочек пирога'), icon=FD + 'apple_pie', deps=['fd.board'],
      desc=[('&7Pies are placed like cakes and eaten slice by slice. Or cut one on the board into slices you can carry around.',
             '&7Пироги ставятся как торты и съедаются по кусочку. Или разрежьте пирог на доске на кусочки, которые можно носить с собой.')]),
    Q('fd.straw', [item(FD + 'straw')], [50], title=('Straw', 'Солома'), deps=['fd.knife'],
      desc=[('&7Straw goes into Straw Bales, &eCanvas&7 (signs and rugs), Safety Nets and, most importantly, &eOrganic Compost&7.',
             '&7Солома идёт на соломенные тюки, &eхолст&7 (таблички и коврики), страховочные сетки и, главное, &eорганический компост&7.'),
            ('&8&oStraw: the backbone of every farm and every scarecrow.', '&8&oСолома — основа любой фермы и любого пугала.')]),
    Q('fd.compost', [item(FD + 'organic_compost')], [75], title=('&2&lSoil: &fOrganic Compost', '&2&lПочва: &fорганический компост'), deps=['fd.start', 'fd.straw'], subtitle=('&7Better dirt, better crops', '&7Земля лучше — урожай лучше'),
      desc=[('&7Place compost on the ground and wait: it slowly rots into &eRich Soil&7. Mushrooms and mycelium next to it speed the process up.',
             '&7Поставьте компост на землю и ждите: он медленно перегнивает в &eплодородную почву&7. Грибы и мицелий рядом ускоряют процесс.')]),
    Q('fd.rich_soil', [item(FD + 'rich_soil')], [100], title=('Rich Soil', 'Плодородная почва'), deps=['fd.compost'],
      desc=[('&7Plants on rich soil grow faster. Till it with a hoe for &eRich Farmland&7 - the best bed for crops.',
             '&7Растения на плодородной почве растут быстрее. Вспашите её мотыгой — получится &eплодородная грядка&7, лучшая постель для культур.')]),
    Q('fd.colony', [anyof(FD + 'brown_mushroom_colony', FD + 'red_mushroom_colony')], [100, (FD + 'rich_soil', 4)],
      title=('Mushroom Farmer', 'Грибник'), icon=FD + 'red_mushroom_colony', deps=['fd.rich_soil'],
      desc=[('&7A mushroom planted on rich soil grows into a &eMushroom Colony&7. Harvest it with shears for a handful of mushrooms without destroying it.',
             '&7Гриб на плодородной почве разрастается в &eгрибную колонию&7. Срезайте её ножницами: грибы будут, а колония останется.'),
            ('&8&oEndless mushrooms for stews - and not a single cow had to be shorn.', '&8&oБесконечные грибы для похлёбок — и ни одну корову не пришлось стричь.')]),
    # heat branch
    info('fd.heat', ('&c&lHeat: &fWhat Counts as Heat', '&c&lОгонь: &fчто считается жаром'), [
        ('&7The cooking pot and the skillet only work on top of a heat source: a &eStove&7, a campfire, fire, lava or a magma block.',
         '&7Котелок и сковорода работают только над источником тепла: &eплитой&7, костром, огнём, лавой или магмовым блоком.'),
        ('&7When the pot is heated you see flames under it in its screen. No flames - no soup.', '&7Если котелок нагрет, в его окне видно пламя. Нет пламени — нет супа.')], ['fd.start'],
        subtitle=('&7Stoves, campfires and magma', '&7Плиты, костры и магма')),
    Q('fd.stove', [item(FD + 'stove')], [75], title=('Stove', 'Плита'), deps=['fd.heat'],
      desc=[('&7The stove is a heat source and a grill in one: up to six items cook on top of it, like on a campfire.',
             '&7Плита — источник тепла и гриль сразу: на ней одновременно готовится до шести продуктов, как на костре.'),
            ('&7Light it with flint and steel, put it out with a shovel.', '&7Разжигается огнивом, тушится лопатой.'),
            ('&8&oComes with a built-in place to burn your fingers.', '&8&oВ комплекте — встроенное место, где можно обжечь пальцы.')]),
    Q('fd.skillet', [item(FD + 'skillet')], [100], title=('Skillet', 'Сковорода'), deps=['fd.stove'],
      desc=[('&7Place the skillet on heat and drop food in - it fries a whole stack, one piece after another.',
             '&7Поставьте сковороду на огонь и положите еду — она пожарит целую стопку, кусок за куском.'),
            ('&7It is also a surprisingly good weapon with a very satisfying &o*bonk*&7.', '&7А ещё это на удивление хорошее оружие с очень приятным звуком &o«бдыщ»&7.')]),
    Q('fd.pot', [item(FD + 'cooking_pot')], [150], title=('&eCooking Pot', '&eКотелок'), deps=['fd.heat'],
      desc=[('&7Put the pot on a heat source and open it. Up to six ingredients go into the grid, and the container for the meal - usually a &ebowl&7 - into the side slot.',
             '&7Поставьте котелок на источник тепла и откройте его. До шести ингредиентов кладутся в сетку, а посуда для блюда — обычно &eмиска&7 — в боковой слот.'),
            ('&7Cooked meals wait inside: take them from the output or right-click the pot with a bowl. You can pick the pot up with the meals still in it.',
             '&7Готовые блюда ждут внутри: заберите их из выхода или нажмите ПКМ по котелку миской. Котелок можно забрать вместе с блюдами внутри.')]),
    info('fd.automation', ('Croptopia and Create', 'Croptopia и Create'), [
        ("&7Many Croptopia dishes are cooked in this pot too, and Croptopia crops count in Farmer's Delight recipes.",
         "&7Многие блюда Croptopia тоже готовятся в этом котелке, а культуры Croptopia подходят в рецепты Farmer's Delight."),
        ('&7With &eSlice and Dice&7 the kitchen runs on Create: the Slicer does cutting board recipes, a heated basin does pot recipes.',
         '&7Со &eSlice and Dice&7 кухня переходит на Create: слайсер выполняет рецепты доски, чан с подогревом — рецепты котелка.')], ['fd.pot']),
    Q('fd.meal', [anyof(FD + 'beef_stew', FD + 'chicken_soup', FD + 'vegetable_soup', FD + 'fish_stew', FD + 'fried_rice', FD + 'pumpkin_soup',
                        FD + 'baked_cod_stew', FD + 'noodle_soup', FD + 'pasta_with_meatballs', FD + 'ratatouille', FD + 'squid_ink_pasta', FD + 'mushroom_rice')],
      [150], title=('First Hot Meal', 'Первое горячее'), icon=FD + 'beef_stew', deps=['fd.pot'],
      desc=[('&7Cook any meal in the pot. Stews and soups restore a lot of hunger and give &eNourishment&7 or &eComfort&7.',
             '&7Приготовьте в котелке любое блюдо. Рагу и супы хорошо насыщают и дают &eсытость&7 или &eуют&7.'),
            ('&8&oGrandma would be proud. Probably.', '&8&oБабушка бы гордилась. Наверное.')]),
    Q('fd.feast', [anyof(FD + 'roast_chicken_block', FD + 'stuffed_pumpkin_block', FD + 'honey_glazed_ham_block', FD + 'shepherds_pie_block', FD + 'rice_roll_medley_block')],
      [250, (FD + 'cooking_pot', 1)], shape='heart', title=('&dA Feast for Everyone', '&dПир на весь мир'), icon=FD + 'roast_chicken_block', deps=['fd.meal'],
      desc=[('&7Feasts are put on the table as blocks. Right-click one with a bowl to take a serving; each feast feeds several people.',
             '&7Пиры ставятся на стол блоком. Нажмите по нему ПКМ миской, чтобы взять порцию; одного пира хватит на несколько человек.'),
            ('&8&oLeaving a roast chicken unattended in a pack with this many mobs is a bold move.', '&8&oОставить запечённую курицу без присмотра в сборке с таким количеством мобов — смелый поступок.')]),
    Q('fd.pets', [anyof(FD + 'dog_food', FD + 'horse_feed')], [100], title=('A Treat for Friends', 'Угощение для друзей'), icon=FD + 'dog_food', deps=['fd.meal'],
      desc=[('&7Feed &eDog Food&7 to a tamed wolf: it heals and gets stronger for a while. &eHorse Feed&7 makes horses faster and better at jumping.',
             '&7Дайте &eсобачий корм&7 прирученному волку: он вылечится и на время станет сильнее. &eКорм для лошадей&7 делает лошадь быстрее и прыгучее.')]),
    # expanded delight
    Q('ed.juicer', [item(ED + 'juicer_item')], [100], title=('&e&lExpanded Delight', '&e&lExpanded Delight'), icon=ED + 'juicer_item', deps=['fd.start'],
      subtitle=('&7Juices, spices and cheese', '&7Соки, специи и сыр'),
      desc=[('&7Expanded Delight adds a &eJuicer&7: fruit and sugar go in, juice comes out - apple, sweet berry, glow berry, melon.',
             '&7Expanded Delight добавляет &eсоковыжималку&7: фрукты и сахар — внутрь, сок — наружу. Яблочный, ягодный, из светящихся ягод, арбузный.')]),
    Q('ed.crops', [anyof(ED + 'peanut', ED + 'sweet_potato', ED + 'chili_pepper', ED + 'asparagus')], [75], title=('New Crops', 'Новые культуры'), icon=ED + 'chili_pepper', deps=['ed.juicer'],
      desc=[('&7Peanuts, sweet potatoes, chili peppers and asparagus grow wild. Peanut butter sandwiches are not a myth.',
             '&7Арахис, батат, перец чили и спаржа растут в дикой природе. Бутерброды с арахисовой пастой — не миф.')]),
    Q('ed.spices', [anyof(ED + 'ground_salt', ED + 'ground_cinnamon')], [100], title=('Salt and Cinnamon', 'Соль и корица'), icon=ED + 'ground_salt', deps=['ed.juicer'],
      desc=[('&7Salt ore hides underground. Grind salt rocks and raw cinnamon with the &eMortar and Pestle&7 - or with a Create millstone.',
             '&7Соляная руда прячется под землёй. Соляные камни и сырую корицу перетирают в &eступке с пестиком&7 — или на жернове Create.')]),
    Q('ed.cheese', [item(ED + 'cheese_wheel')], [200], shape='pentagon', title=('&eSay Cheese!', '&eСкажите «сыр»!'), deps=['ed.spices'],
      desc=[('&7A cheese wheel is mixed from milk and berries in a heated Create mixer. Cut it on the board for slices: mac and cheese, grilled cheese and cheesy asparagus need them.',
             '&7Сырную голову замешивают из молока и ягод в нагретом смесителе Create. Режьте её на доске на ломтики: они нужны для макарон с сыром, сырных тостов и спаржи с беконом.')]),
]

# ================================================================ HerbalBrews
HB = 'herbalbrews:'
tea = [
    Q('hb.start', [check('Kettle on!', 'Ставлю чайник!')], [50], icon=HB + 'tea_kettle',
      title=('&a&lTea Time', '&a&lЧайная церемония'), subtitle=("&7Five o'clock, every day", '&7Пять часов, каждый день'),
      desc=[('&7HerbalBrews brings tea, coffee and herbal brews: grow the plants, dry the leaves, boil the kettle. Every cup gives a useful effect.',
             '&7HerbalBrews добавляет чай, кофе и травяные отвары: вырастите растения, высушите листья, вскипятите чайник. Каждая чашка даёт полезный эффект.'),
            ('&8&oNo problem in this world cannot be improved by a cup of tea. Except creepers.', '&8&oНет в этом мире проблемы, которую не улучшила бы чашка чая. Кроме криперов.')]),
    Q('hb.plants', [anyof(HB + 'green_tea_leaf', HB + 'coffee_beans', HB + 'lavender', HB + 'hibiscus', HB + 'tea_blossom', HB + 'wild_coffee_plant')],
      [75], title=('&a&lHerbs: &fHerb Hunting', '&a&lТравы: &fохота за травами'), icon=HB + 'green_tea_leaf', deps=['hb.start'], subtitle=('&7Where it all grows', '&7Где всё растёт'),
      desc=[('&7Find any tea or coffee plant to start.', '&7Найдите любое чайное или кофейное растение, чтобы начать.')]),
    info('hb.where', ('Where Herbs Grow', 'Где растут травы'), [
        ('&7Wild coffee, rooibos and yerba mate grow around the world, lavender in the mountains, hibiscus in warm places.',
         '&7Дикий кофе, ройбуш и йерба-мате растут по всему миру, лаванда — в горах, гибискус — в тёплых краях.'),
        ('&7Tea plants are the shy ones: they show up when you carefully break flowers with shears.', '&7Чайные кусты самые скромные: они находятся, если аккуратно срезать цветы ножницами.')], ['hb.plants']),
    Q('hb.dry', [anyof(HB + 'dried_green_tea', HB + 'dried_black_tea')], [100], title=('The Art of Drying', 'Искусство сушки'), icon=HB + 'dried_green_tea', deps=['hb.plants'],
      desc=[('&7Craft fresh leaves into a &eTea Leaf block&7 and place it in the world - it dries by itself over time:',
             '&7Соберите свежие листья в &eблок чайных листьев&7 и поставьте его в мире — со временем он высохнет сам:'),
            ('&e- fresh green leaves&7 become dried green tea;\n&e- a block of dried green tea&7 ferments into black tea.',
             '&e— свежие зелёные листья&7 становятся сушёным зелёным чаем;\n&e— блок сушёного зелёного чая&7 ферментируется в чёрный.')]),
    Q('hb.oolong', [anyof(HB + 'dried_oolong_tea', HB + 'mixed_tea_leaf_block')], [100], title=('Oolong', 'Улун'), icon=HB + 'dried_oolong_tea', deps=['hb.dry'],
      desc=[('&7Craft a &emixed block&7 from green and black tea and let it rest: it turns into oolong - the most refined of the three.',
             '&7Соберите &eсмешанный блок&7 из зелёного и чёрного чая и дайте ему полежать: он превратится в улун — самый изысканный из трёх.')]),
    Q('hb.kettle', [item(HB + 'tea_kettle')], [150], title=('&e&lBrewing: &fTea Kettle', '&e&lЗаварка: &fчайник'), deps=['hb.start'], subtitle=('&7Water, heat, leaves', '&7Вода, жар, листья'),
      desc=[('&7A brew needs dried leaves (or beans), sugar and an empty bottle. Wait for the timer - and the tea is ready.',
             '&7Для напитка нужны сушёные листья (или зёрна), сахар и пустая бутылка. Дождитесь таймера — и чай готов.')]),
    info('hb.heat', ('Heat and Water', 'Жар и вода'), [
        ('&7Put the kettle on a &eStove&7 and pour in water. The kettle tooltip shows the water level, the heat level and the time left.',
         '&7Поставьте чайник на &eплиту&7 и налейте воды. В подсказке чайника видны уровень воды, нагрев и оставшееся время.'),
        ('&7Some brews need a lot of heat: throw in &eBlaze Powder&7 to raise it.', '&7Некоторым напиткам нужен сильный жар: подкиньте &eогненный порошок&7, чтобы поднять его.')], ['hb.kettle']),
    Q('hb.stove', [item(HB + 'stove')], [75], title=('Stove', 'Плита'), deps=['hb.kettle'],
      desc=[('&7The HerbalBrews stove heats the kettle and doubles as a cooking spot.', '&7Плита HerbalBrews греет чайник, а заодно на ней можно готовить.')]),
    Q('hb.tea', [anyof(HB + 'green_tea', HB + 'black_tea', HB + 'oolong_tea', HB + 'hibiscus_tea', HB + 'lavender_tea', HB + 'rooibos_tea', HB + 'yerba_mate_tea')],
      [150], title=('First Cup', 'Первая чашка'), icon=HB + 'green_tea', deps=['hb.kettle'],
      desc=[('&7Each tea has its own effect - toughness, faster mining, resistance and more. Teas can be placed as cups on a table.',
             '&7У каждого чая свой эффект: стойкость, быстрая добыча, сопротивление и другие. Чашки можно ставить на стол.')]),
    Q('hb.coffee', [anyof(HB + 'coffee', HB + 'milk_coffee')], [100], title=('Espresso Yourself', 'Кофе-брейк'), icon=HB + 'coffee', deps=['hb.tea'],
      desc=[('&7Coffee beans brew into coffee. Combine a cup of coffee with a milk bucket for a milk coffee.', '&7Из кофейных зёрен варится кофе. Соедините чашку кофе с ведром молока — получится кофе с молоком.'),
            ('&8&oThe official fuel of every miner on a night shift.', '&8&oОфициальное топливо каждого шахтёра в ночную смену.')]),
    Q('hb.jug', [item(HB + 'jug')], [75], title=('Jug', 'Кувшин'), deps=['hb.tea'],
      desc=[('&7A jug stores your best brews in one place - and looks great on a kitchen shelf.', '&7Кувшин хранит лучшие напитки в одном месте и отлично смотрится на кухонной полке.')]),
    Q('hb.flask', [item(HB + 'flask')], [200], title=('&d&lCauldron: &fFlask', '&d&lКотёл: &fфляга'), deps=['hb.start'], subtitle=('&7All effects in one sip', '&7Все эффекты одним глотком'),
      desc=[('&7The HerbalBrews cauldron combines potions into a single &eFlask&7 that carries all their effects.',
             '&7Котёл HerbalBrews объединяет зелья в одну &eфлягу&7 со всеми их эффектами.')]),
    info('hb.infusion', ('Herbal Infusion', 'Травяной настой'), [
        ('&7The cauldron needs a catalyst: &eHerbal Infusion&7, crafted from dried green tea, black tea and oolong. So the tea branch pays off twice.',
         '&7Котлу нужен катализатор — &eтравяной настой&7 из сушёного зелёного, чёрного чая и улуна. Так что чайная ветка окупается дважды.')], ['hb.flask']),
    Q('hb.hat', [anyof(HB + 'witch_hat', HB + 'top_hat')], [100], title=('&5Fancy Hats', '&5Шляпная мода'), icon=HB + 'witch_hat', deps=['hb.flask'],
      desc=[('&7The Witch Hat and the Top Hat reduce magical damage while worn. Style and protection.', '&7Ведьмина шляпа и цилиндр снижают магический урон, пока надеты. Стиль и защита.'),
            ('&8&oA gentleman always wears a hat. Especially when a witch is throwing potions at him.', '&8&oДжентльмен всегда в шляпе. Особенно когда ведьма кидается в него зельями.')]),
]

# ================================================================ Brewery
BR = 'brewery:'
brewery = [
    Q('br.start', [check('Prosit!', 'Прозит!')], [50], icon=BR + 'beer_mug',
      title=('&6&lThe Brewery', '&6&lПивоварня'), subtitle=('&7Grain, patience and a little chaos', '&7Зерно, терпение и немного хаоса'),
      desc=[('&7Brewery adds a real brewing process: grow and dry the grain, build a brewing station and keep it under control while the beer cooks.',
             '&7Brewery добавляет настоящую варку: вырастите и высушите зерно, постройте пивоварню и держите её под контролем, пока варится пиво.'),
            ('&8&oPixel pints are for fun; real ones are for moderation. The quest book was legally obliged to say this.',
             '&8&oПиксельное пиво — для веселья, настоящее — в меру. Книга квестов была обязана это сказать.')]),
    # ingredients
    Q('br.crops', [anyof(BR + 'barley_seeds', BR + 'hops_seeds', BR + 'corn_seeds', BR + 'barley', BR + 'hops', BR + 'corn')],
      [75], title=('&a&lIngredients: &fHops and Barley', '&a&lСырьё: &fхмель и ячмень'), icon=BR + 'hops', deps=['br.start'], subtitle=('&7From the field to the kettle', '&7С поля в котёл'),
      desc=[('&7Wild hops, barley and corn grow in the world. Barley and corn are farmed like wheat.', '&7Дикие хмель, ячмень и кукуруза растут по всему миру. Ячмень и кукурузу выращивают как пшеницу.')]),
    Q('br.rope', [item(BR + 'rope')], [50], title=('Support for Hops', 'Опора для хмеля'), deps=['br.crops'],
      desc=[('&7Hops grow tall and need support: stretch a Brewery &erope&7 above them. Ropes tie to fence posts and tripwire hooks.',
             '&7Хмель растёт высоким и нуждается в опоре: натяните над ним &eверёвку&7 из Brewery. Верёвки привязываются к столбам заборов и крюкам растяжки.')]),
    Q('br.silo', [item(BR + 'silo_wood')], [100], title=('Silo', 'Силос'), deps=['br.crops'],
      desc=[('&7Beer needs &edried&7 grain. Put wheat, barley or corn into the Silo and give it time.', '&7Пиву нужно &eсушёное&7 зерно. Положите пшеницу, ячмень или кукурузу в силос и дайте ему время.'),
            ('&7Silos are expandable: stack several into a tower for more space. The copper silo is made on a smithing table - with a Sentry armor trim template, of all things.',
             '&7Силосы расширяются: составьте несколько в башню, чтобы влезло больше. Медный силос делается на кузнечном столе — почему-то с шаблоном отделки «Страж».'),
            ('&8&oThe pillagers would like their template back.', '&8&oРазбойники просят вернуть их шаблон.')]),
    Q('br.dried', [anyof(BR + 'dried_barley', BR + 'dried_wheat', BR + 'dried_corn')], [75], title=('Dried Grain', 'Сушёное зерно'), icon=BR + 'dried_barley', deps=['br.silo'],
      desc=[('&7Dried barley, wheat and corn are the base of every beer and whiskey.', '&7Сушёные ячмень, пшеница и кукуруза — основа любого пива и виски.')]),
    info('br.recipes', ('Recipe Card', 'Карта рецептов'), [
        ('&7Three ingredients per brew:', '&7Три ингредиента на варку:'),
        ('&eWheat / Barley Beer&7 - hops + 2 dried wheat / barley\n&eHops Beer&7 - 3 hops\n&eHaley Beer&7 - hops + 2 popped chorus fruit\n&eWhiskey&7 - 2 dried grains + brown mushroom (copper station)',
         '&eпшеничное / ячменное&7 — хмель + 2 сушёной пшеницы / ячменя\n&eхмелевое&7 — 3 хмеля\n&eпиво «Хейли»&7 — хмель + 2 жареных плода хоруса\n&eвиски&7 — 2 сушёных зерна + коричневый гриб (медная станция)')], ['br.crops']),
    # station
    Q('br.station', [item(BR + 'wooden_brewingstation')], [150], title=('&e&lBrewing: &fStation', '&e&lВарка: &fпивоварня'), deps=['br.start'], subtitle=('&7Kettle, oven, timer, whistle', '&7Котёл, печь, таймер, свисток'),
      desc=[('&7The station needs a free &e2x2x2&7 space. It is a kettle, an oven, a timer and a whistle in one.',
             '&7Станции нужно свободное место &e2x2x2&7. В ней сразу котёл, печь, таймер и свисток.'),
            ('&7How to brew:\n&e1.&7 Pour a water bucket into the kettle.\n&e2.&7 Add three ingredients (right-click; an empty hand takes the last one back).\n&e3.&7 Light the oven: right-click it with any furnace fuel.',
             '&7Как варить:\n&e1.&7 Вылейте в котёл ведро воды.\n&e2.&7 Добавьте три ингредиента (ПКМ; пустой рукой можно забрать последний обратно).\n&e3.&7 Разожгите печь: нажмите по ней ПКМ любым топливом для печи.'),
            ('&7Brewing takes about a minute - and it will not be a quiet minute.', '&7Варка длится около минуты — и спокойной эта минута не будет.')]),
    info('br.events', ('&cKeep It Under Control', '&cДержите варку под контролем'), [
        ('&7While the beer cooks, the station keeps causing trouble:', '&7Пока пиво варится, станция подкидывает проблемы:'),
        ('&e- the oven cools down&7: feed it more fuel;\n&e- the kettle overflows&7: scoop the excess with an empty bucket;\n&e- the whistle shrieks and the kettle runs dry&7: top it up with a water bucket;\n&e- the timer rings&7: click the timer.',
         '&e— печь остывает&7: подбросьте топлива;\n&e— котёл переливается&7: вычерпайте лишнее пустым ведром;\n&e— свисток визжит, котёл пересыхает&7: долейте ведро воды;\n&e— звенит таймер&7: нажмите на таймер.')], ['br.station'], rewards=(100,)),
    info('br.quality', ('Quality', 'Качество'), [
        ('&7Every fixed problem raises the beer &equality&7 and the number of mugs you get. The mug tooltip shows the quality.',
         '&7Каждая решённая проблема повышает &eкачество&7 пива и число кружек. Качество видно в подсказке кружки.'),
        ('&7Fix none at all and the brew may come alive as angry &cBeer Elementals&7.', '&7Не решите ни одной — и варево может ожить в виде злых &cпивных элементалей&7.')], ['br.events']),
    Q('br.elemental', [kill(BR + 'beer_elemental', 'Defeat a Beer Elemental', 'Победить пивного элементаля')], [250],
      shape='pentagon', icon=BR + 'beer_elemental_spawn_egg', title=('&cFoamy Foe', '&cПенный противник'), deps=['br.quality'],
      desc=[('&7A neglected brew sometimes climbs out of the kettle on its own. Beat the Beer Elemental and remember: this is why you watch the timer.',
             '&7Заброшенное варево иногда само вылезает из котла. Победите пивного элементаля и запомните: вот зачем следить за таймером.')]),
    Q('br.beer', [anyof(BR + 'beer_wheat', BR + 'beer_barley', BR + 'beer_hops', BR + 'beer_haley')], [200, (BR + 'beer_mug', 4)],
      title=('&6&lBeer: &fFirst Pint', '&6&lПиво: &fпервая кружка'), icon=BR + 'beer_barley', deps=['br.start', 'br.events'], subtitle=('&7Pour, drink, upgrade', '&7Налить, выпить, улучшить'),
      desc=[('&7When the kettle is full of beer, right-click it with an empty &eBeer Mug&7. Every beer has its own effect; mugs can be put on tables, too.',
             '&7Когда котёл полон пива, нажмите по нему ПКМ пустой &eпивной кружкой&7. У каждого пива свой эффект; кружки можно ставить на стол.')]),
    info('br.drunk', ('&dIntoxication', '&dОпьянение'), [
        ('&7Every drink raises your intoxication. A little is fine. More - and the world starts to sway. Too much ends in a &cBlackout&7, and we will not spoil what happens next.',
         '&7Каждая кружка повышает опьянение. Немного — не страшно. Больше — и мир начинает качаться. Перебор заканчивается &cпровалом в памяти&7, и что будет дальше, мы не расскажем.'),
        ('&7The &eBreathalyzer&7 tells you how much you have had. The Brewfest outfit makes you fully immune to intoxication.',
         '&7&eАлкотестер&7 покажет, сколько вы выпили. Костюм пивного фестиваля даёт полную невосприимчивость к опьянению.')], ['br.beer']),
    Q('br.copper', [item(BR + 'copper_brewingstation')], [200], title=('Copper Brewing Station', 'Медная пивоварня'), deps=['br.beer'],
      desc=[('&7Upgrade the station with copper on a smithing table. Only a copper station can brew &ewhiskey&7.',
             '&7Улучшите станцию медью на кузнечном столе. Только медная станция варит &eвиски&7.')]),
    Q('br.whiskey', [anyof(BR + 'whiskey_jojannik', BR + 'whiskey_lilitusinglemalt', BR + 'whiskey_maggoallan', BR + 'whiskey_cristelwalker', BR + 'whiskey_carrasconlabel')],
      [200], title=('A Dram of Whiskey', 'Глоток виски'), icon=BR + 'whiskey_jojannik', deps=['br.copper'],
      desc=[('&7Five whiskeys, each named after someone who helped make the mod. The grain combination decides which one you get.',
             '&7Пять сортов виски, каждый назван в честь человека, помогавшего делать мод. Какой получится, решает сочетание зерна.')]),
    Q('br.netherite', [item(BR + 'netherite_brewingstation')], [400], shape='pentagon', title=('&5Netherite Brewing Station', '&5Незеритовая пивоварня'), deps=['br.whiskey'],
      desc=[('&7The final upgrade: everything brewed on a netherite station comes out at top quality, no matter what.',
             '&7Финальное улучшение: всё, что сварено на незеритовой станции, выходит высшего качества, что бы ни случилось.'),
            ('&8&oA brewery made of the strongest material in the game. Priorities.', '&8&oПивоварня из самого прочного материала в игре. Приоритеты.')]),
    # pub
    Q('br.food', [anyof(BR + 'pretzel', BR + 'sausage', BR + 'pork_knuckle', BR + 'fried_chicken', BR + 'half_chicken', BR + 'dumplings', BR + 'mashed_potatoes', BR + 'potato_salad', BR + 'gingerbread')],
      [100], title=('&6&lPub: &fOktoberfest', '&6&lПивная: &fОктоберфест'), icon=BR + 'pretzel', deps=['br.start'], subtitle=('&7Something to go with it', '&7Чем закусить'),
      desc=[('&7Pretzels, sausages, pork knuckle and dumplings. Hearty dishes give &eStuffed&7: you stay full for minutes.',
             '&7Брецели, колбаски, свиная рулька и клёцки. Сытные блюда дают эффект &eнаелся&7: вы остаётесь сытым несколько минут.')]),
    Q('br.counter', [item(BR + 'bar_counter')], [100], title=('Open a Pub', 'Открыть пивную'), deps=['br.food'],
      desc=[('&7The Bar Counter is a villager workstation: an unemployed villager next to it becomes a &eBrewmaster&7. He sells the Brewfest outfit that protects you from intoxication.',
             '&7Барная стойка — рабочее место жителя: безработный житель рядом с ней станет &eпивоваром&7. Он продаёт костюм пивного фестиваля, защищающий от опьянения.')]),
]

# ================================================================ Vinery
VN = 'vinery:'
vinery = [
    Q('vn.start', [check('To the vineyard!', 'На виноградник!')], [50], icon=VN + 'red_wine',
      title=('&5&lThe Vineyard', '&5&lВиноградник'), subtitle=('&7In vino veritas', '&7Истина в вине'),
      desc=[('&7Vinery is about grapes, apples and patience: press the fruit, ferment the juice in a barrel and let the wine age.',
             '&7Vinery — это виноград, яблоки и терпение: выжмите фрукты, сбродите сок в бочке и дайте вину настояться.'),
            ('&8&oA good wine needs years. Luckily, a Minecraft year is a lot shorter.', '&8&oХорошему вину нужны годы. К счастью, год в Minecraft намного короче.')]),
    # grapes
    Q('vn.grapes', [anyof(VN + 'red_grape', VN + 'white_grape', VN + 'red_grape_seeds', VN + 'white_grape_seeds', VN + 'savanna_grapes_red', VN + 'savanna_grapes_white',
                          VN + 'taiga_grapes_red', VN + 'taiga_grapes_white', VN + 'jungle_grapes_red', VN + 'jungle_grapes_white')],
      [75], title=('&5&lVineyard: &fWild Grapes', '&5&lВиноградник: &fдикий виноград'), icon=VN + 'red_grape', deps=['vn.start'], subtitle=('&7Every biome, its own grape', '&7В каждом биоме свой сорт'),
      desc=[('&7Grape bushes grow in the wild. Pick any grapes or seeds to start your vineyard.', '&7Кусты винограда растут в дикой природе. Соберите любые ягоды или семена, чтобы заложить виноградник.')]),
    info('vn.varieties', ('Grape Varieties', 'Сорта винограда'), [
        ('&7Red and white grapes come in several varieties: common, &esavanna&7, &etaiga&7 and &ejungle&7 - each in its own biome. The Nether has crimson and warped grapes.',
         '&7Красный и белый виноград бывает нескольких сортов: обычный, &eсаванновый&7, &eтаёжный&7 и &eтропический&7 — каждый в своём биоме. В Незере растёт багровый и искажённый.'),
        ('&7Each variety gives its own juice, and wines ask for specific juices.', '&7Каждый сорт даёт свой сок, а вина требуют определённых соков.')], ['vn.grapes']),
    Q('vn.stem', [item(VN + 'grapevine_stem')], [75], title=('Grapevine Stem', 'Виноградная опора'), deps=['vn.grapes'],
      desc=[('&7Plant grape seeds on a Grapevine Stem for a much bigger harvest.', '&7Сажайте семена винограда на виноградную опору — урожай будет намного больше.')]),
    Q('vn.lattice', [anyof(VN + 'oak_lattice', VN + 'spruce_lattice', VN + 'birch_lattice', VN + 'jungle_lattice', VN + 'dark_oak_lattice', VN + 'acacia_lattice', VN + 'cherry_lattice')],
      [50], title=('Lattice', 'Решётка'), icon=VN + 'oak_lattice', deps=['vn.stem'],
      desc=[('&7Jungle grapes prefer to climb a lattice. A wall of grapevines is also just pretty.', '&7Тропический виноград предпочитает виться по решётке. А стена из лозы — это ещё и красиво.')]),
    Q('vn.pot', [item(VN + 'grapevine_pot')], [150], title=('&eStomping Vat', '&eЧан для давки'), deps=['vn.grapes'],
      desc=[('&7The Grapevine Pot is a vat for stomping grapes. Throw grapes in and &ejump&7 on them - the old-fashioned way. Collect the juice with a bottle.',
             '&7Виноградный чан — бочка для давки винограда. Бросьте виноград внутрь и &eпрыгайте&7 по нему — по старинке. Сок собирайте бутылкой.'),
            ('&8&oNo, you do not have to take your boots off.', '&8&oНет, сапоги снимать не обязательно.')]),
    Q('vn.juice', [anyof(VN + 'red_grapejuice', VN + 'white_grapejuice', VN + 'red_savanna_grapejuice', VN + 'white_savanna_grapejuice', VN + 'red_taiga_grapejuice',
                         VN + 'white_taiga_grapejuice', VN + 'red_jungle_grapejuice', VN + 'white_jungle_grapejuice')],
      [100], title=('Grape Juice', 'Виноградный сок'), icon=VN + 'red_grapejuice', deps=['vn.pot'],
      desc=[('&7Grape juice is the base of every wine.', '&7Виноградный сок — основа любого вина.')]),
    # barrel
    Q('vn.barrel', [item(VN + 'fermentation_barrel')], [150], title=('&6&lCellar: &fFermentation Barrel', '&6&lПогреб: &fбродильная бочка'), deps=['vn.start'], subtitle=('&7Where juice becomes wine', '&7Где сок становится вином'),
      desc=[('&7Pour juice into the barrel, add the recipe ingredients and an empty wine bottle, and wait.', '&7Залейте сок в бочку, добавьте ингредиенты рецепта и пустую винную бутылку и ждите.')]),
    info('vn.ferment', ('How Fermentation Works', 'Как идёт брожение'), [
        ('&7The barrel tooltip shows how much of each juice is inside. A recipe takes a certain amount of a certain juice plus extra ingredients - sugar, berries, even iron.',
         '&7В подсказке бочки видно, сколько какого сока внутри. Рецепт забирает определённое количество определённого сока плюс добавки — сахар, ягоды, даже железо.'),
        ('&aTip:&7 open EMI on any wine to see the juice type, amount and ingredients it needs.', '&aСовет:&7 откройте EMI на любом вине, чтобы увидеть тип и количество сока и нужные ингредиенты.')], ['vn.barrel']),
    Q('vn.bottle', [item(VN + 'wine_bottle')], [50], title=('Wine Bottle', 'Винная бутылка'), deps=['vn.barrel'],
      desc=[('&7Every wine needs an empty wine bottle. Wines come in small and big bottles - big racks hold both.', '&7Каждому вину нужна пустая винная бутылка. Вина бывают в малых и больших бутылках — большие стеллажи вмещают оба размера.')]),
    Q('vn.wine', [anyof(VN + 'red_wine', VN + 'noir_wine', VN + 'cherry_wine', VN + 'apple_wine', VN + 'clark_wine', VN + 'bolvar_wine', VN + 'cristel_wine', VN + 'chenet_wine',
                        VN + 'eiswein', VN + 'solaris_wine', VN + 'mellohi_wine', VN + 'lilitu_wine', VN + 'aegis_wine', VN + 'magnetic_wine', VN + 'glowing_wine', VN + 'jellie_wine', VN + 'chorus_wine')],
      [200], title=('First Bottle', 'Первая бутылка'), icon=VN + 'noir_wine', deps=['vn.barrel'],
      desc=[('&7Every wine gives its own effect. Bottles can be placed as decoration.', '&7Каждое вино даёт свой эффект. Бутылки можно ставить как украшение.')]),
    info('vn.age', ('&6Vintage', '&6Выдержка'), [
        ('&7Wine ages with in-game days. The tooltip shows its &eAge&7 and how many days are left until the quality improves - the older, the stronger the effect.',
         '&7Вино стареет с игровыми днями. В подсказке видны его &eвозраст&7 и сколько дней осталось до улучшения качества: чем старше, тем сильнее эффект.'),
        ('&7Legend has it that a bottle of Lilitu wine aged fifteen years is perfection.', '&7Говорят, что бутылка вина «Лилиту» пятнадцатилетней выдержки — совершенство.'),
        ('&8&oA true connoisseur never drinks the bottle. A true adventurer drinks it before the boss fight.',
         '&8&oИстинный ценитель никогда не пьёт бутылку. Истинный искатель приключений пьёт её перед боссом.')], ['vn.wine'], rewards=(100,)),
    Q('vn.rack', [anyof(VN + 'oak_wine_rack_big', VN + 'oak_wine_rack_mid', VN + 'oak_wine_rack_small', VN + 'spruce_wine_rack_big', VN + 'dark_cherry_wine_rack_big', VN + 'dark_oak_wine_rack_mid')],
      [75], title=('Wine Cellar', 'Винный погреб'), icon=VN + 'oak_wine_rack_big', deps=['vn.age'],
      desc=[('&7Big racks hold every bottle size, small ones only small bottles. A cellar full of aging wine is the best kind of base decoration.',
             '&7Большие стеллажи вмещают бутылки любого размера, маленькие — только малые. Погреб с выдерживающимся вином — лучшее украшение базы.')]),
    # orchard
    Q('vn.trees', [anyof(VN + 'cherry', VN + 'apple_tree_sapling', VN + 'dark_cherry_sapling')], [75], title=('&c&lOrchard: &fApples and Cherries', '&c&lСад: &fяблоки и вишни'), icon=VN + 'cherry', deps=['vn.start'],
      subtitle=('&7Cider and cherry wine', '&7Сидр и вишнёвое вино'),
      desc=[('&7Apple and cherry trees grow in plains. Their fruit makes cider, apple wine and cherry wine.', '&7Яблони и вишни растут на равнинах. Из их плодов делают сидр, яблочное и вишнёвое вино.')]),
    Q('vn.press', [item(VN + 'apple_press')], [100], title=('Apple Press', 'Яблочный пресс'), deps=['vn.trees'],
      desc=[('&7Press apples into &eApple Mash&7, then turn the mash into &eApple Juice&7 in the same press with an empty wine bottle.',
             '&7Прессуйте яблоки в &eяблочное пюре&7, а затем в том же прессе превратите пюре в &eяблочный сок&7 с пустой винной бутылкой.')]),
    Q('vn.cider', [anyof(VN + 'apple_juice', VN + 'apple_cider', VN + 'apple_wine', VN + 'cherry_wine')], [100], title=('Cider House', 'Сидрерия'), icon=VN + 'apple_cider', deps=['vn.press'],
      desc=[('&7Apple juice ferments into cider and apple wine in the same barrel as grape juice.', '&7Яблочный сок бродит в сидр и яблочное вино в той же бочке, что и виноградный.')]),
]

# ================================================================ Rest and Leisure
leisure = [
    Q('ls.start', [check('Time for a break', 'Пора отдохнуть')], [50], icon='comforts:sleeping_bag_red',
      title=('&b&lRest and Leisure', '&b&lПривал и досуг'), subtitle=('&7Even heroes need a nap', '&7Даже героям нужно вздремнуть'),
      desc=[('&7Adventures are tiring. Here are a few things for camping, music and doing absolutely nothing useful.',
             '&7Приключения утомляют. Вот несколько вещей для походов, музыки и совершенно бесполезного времяпрепровождения.')]),
    Q('ls.bag', [anyof(*('comforts:sleeping_bag_' + c for c in ('red', 'white', 'black', 'blue', 'brown', 'green', 'yellow', 'orange', 'purple', 'cyan', 'gray', 'light_gray', 'light_blue', 'lime', 'pink', 'magenta')))],
      [100], title=('&b&lCamp: &fSleeping Bag', '&b&lЛагерь: &fспальный мешок'), icon='comforts:sleeping_bag_red', deps=['ls.start'], subtitle=('&7Sleep anywhere', '&7Спать где угодно'),
      desc=[('&7Sleep through the night anywhere - and your respawn point stays at home. Perfect for long expeditions.',
             '&7Проспите ночь где угодно — точка возрождения при этом останется дома. Идеально для долгих вылазок.'),
            ('&8&oThe ground is cold and lumpy. Your character sleeps like a baby anyway.', '&8&oЗемля холодная и бугристая. Персонаж всё равно спит как младенец.')]),
    Q('ls.hammock', [anyof(*('comforts:hammock_' + c for c in ('red', 'white', 'black', 'blue', 'brown', 'green', 'yellow', 'orange', 'purple', 'cyan', 'gray', 'light_gray', 'light_blue', 'lime', 'pink', 'magenta')))],
      [100], title=('Hammock', 'Гамак'), icon='comforts:hammock_green', deps=['ls.bag'],
      desc=[('&7Hang a hammock between two &eRope and Nail&7 on opposite walls. A hammock lets you sleep through the &eday&7 to skip to the night.',
             '&7Повесьте гамак между двумя &eверёвками с гвоздём&7 на противоположных стенах. В гамаке можно проспать &eдень&7 до самой ночи.'),
            ('&8&oFor those who prefer to hunt at night. Or just to sleep a lot.', '&8&oДля тех, кто охотится ночью. Или просто любит поспать.')]),
    Q('ls.music', [anyof(*('immersive_melodies:' + i for i in ('lute', 'flute', 'piano', 'vielle', 'didgeridoo', 'bagpipe', 'handpan', 'tiny_drum', 'triangle', 'trumpet', 'ender_bass')))],
      [100], title=('&d&lMusic: &fMinstrel', '&d&lМузыка: &fменестрель'), icon='immersive_melodies:lute', deps=['ls.start'], subtitle=('&7Play it again, Steve', '&7Сыграй ещё, Стив'),
      desc=[('&7Pick an instrument from Immersive Melodies, right-click and choose a melody. Your character really plays it, with fingers moving on the strings.',
             '&7Возьмите инструмент из Immersive Melodies, нажмите ПКМ и выберите мелодию. Персонаж действительно играет её, перебирая струны пальцами.'),
            ('&8&oThe bagpipe is technically an instrument. Your neighbors may disagree.', '&8&oВолынка формально считается инструментом. Соседи могут не согласиться.')]),
    info('ls.band', ('Start a Band', 'Соберите группу'), [
        ('&7Friends with instruments can join in and play the same melody together - lute, drums and a very enthusiastic triangle.',
         '&7Друзья с инструментами могут подыграть ту же мелодию: лютня, барабаны и очень увлечённый треугольник.')], ['ls.music']),
    info('ls.seat', ('&e&lHome: &fTake a Seat', '&e&lДом: &fприсаживайтесь'), [
        ('&7Chairs, benches and couches from Handcrafted are made for sitting: right-click one with an empty hand. The &eHammer&7 changes the look of some furniture.',
         '&7Стулья, скамьи и диваны из Handcrafted созданы, чтобы на них сидеть: нажмите по ним ПКМ пустой рукой. &eМолоток&7 меняет вид некоторой мебели.')], ['ls.start'],
        subtitle=('&7Furniture you can use', '&7Мебель, которой можно пользоваться')),
    Q('ls.pebble', [item('twigs:pebble')], [50], title=('Skipping Stones', 'Блинчики'), deps=['ls.seat'],
      desc=[('&7Pebbles from Twigs lie on the ground everywhere. Throw them - at the water, at a friend, at a zombie. Results vary.',
             '&7Камешки из Twigs валяются повсюду. Бросайте их — в воду, в друга, в зомби. Результат разный.')]),
    Q('ls.blahaj', [anyof('newblahaj:blue_shark', 'newblahaj:gray_shark', 'newblahaj:blue_whale', 'newblahaj:bread', 'newblahaj:brown_bear', 'newblahaj:capybara')],
      [150], shape='heart', title=('&dThe Most Important Quest', '&dСамый важный квест'), icon='newblahaj:blue_shark', deps=['ls.seat'],
      desc=[('&7Get a plush shark. It does nothing. It is perfect.', '&7Добудьте плюшевую акулу. Она ничего не делает. Она идеальна.'),
            ('&8&oScientists agree: a base with a plush shark is 100 times cosier. The scientists were the shark.',
             '&8&oУчёные сходятся во мнении: база с плюшевой акулой в сто раз уютнее. Учёными была акула.')]),
]

# ================================================================ Create: New Age
NA = 'create_new_age:'
newage = [
    Q('na.start', [check("It's electric!", 'Да будет ток!')], [75], shape='gear', icon=NA + 'generator_coil',
      title=('&b&lCreate: New Age', '&b&lCreate: Новая эра'), subtitle=('&7Rotation into electricity and back', '&7Вращение в электричество и обратно'),
      desc=[('&7Create: New Age adds electricity to Create: generators, wires, motors, an Energizer for charged materials, solar heat and even a nuclear reactor.',
             '&7Create: New Age добавляет в Create электричество: генераторы, провода, моторы, энерджайзер для заряженных материалов, солнечное тепло и даже ядерный реактор.'),
            ('&7Almost every block here has a Ponder scene - hold &eW&7 over it.', '&7Почти у каждого блока здесь есть сцена Ponder — зажмите &eW&7, наведя на него курсор.')],
      deps=[CREATE_CASING]),
    # generation
    Q('na.coil', [item(NA + 'generator_coil'), item(NA + 'carbon_brushes')], [200], title=('&e&lPower: &fGenerator', '&e&lЭнергия: &fгенератор'), icon=NA + 'generator_coil', deps=['na.start'],
      subtitle=('&7Spin it, surround it, collect it', '&7Крутите, окружите, соберите'),
      desc=[('&7Spin a &eGenerator Coil&7 surrounded by magnets and it produces electricity; &eCarbon Brushes&7 collect it.',
             '&7Вращайте &eкатушку генератора&7, окружённую магнитами, — она вырабатывает электричество; &eугольные щётки&7 его собирают.'),
            ('&cThe coil makes only electricity, not rotation.', '&cКатушка даёт только электричество, а не вращение.')]),
    Q('na.magnet', [anyof(NA + 'magnetite_block', NA + 'redstone_magnet', NA + 'layered_magnet', NA + 'fluxuated_magnetite', NA + 'netherite_magnet')],
      [100], title=('Magnets', 'Магниты'), icon=NA + 'magnetite_block', deps=['na.coil'],
      desc=[('&7Magnetite is the basic magnet; redstone, layered, fluxuated and netherite magnets are stronger.', '&7Магнетит — базовый магнит; редстоун-, слоистые, флюксовые и незеритовые магниты сильнее.')]),
    info('na.efficiency', ('Efficiency', 'КПД'), [
        ('&7Stronger magnets turn more of the rotation into power: efficiency grows from a third to a half and more. But a more efficient coil also takes more stress units.',
         '&7Чем сильнее магниты, тем больше вращения превращается в энергию: КПД растёт с трети до половины и выше. Но эффективная катушка и нагрузки забирает больше.'),
        ("&7Check the coil with Engineer's Goggles to see its stats.", '&7Посмотрите на катушку в инженерных очках, чтобы увидеть её показатели.')], ['na.magnet']),
    Q('na.wire', [item(NA + 'electrical_connector'), item(NA + 'copper_wire')], [150], title=('&b&lGrid: &fWiring', '&b&lСеть: &fпроводка'), icon=NA + 'copper_wire', deps=['na.start', 'na.coil'], subtitle=('&7From the generator to the machines', '&7От генератора к машинам'),
      desc=[('&7Place &eElectrical Connectors&7 and link them with wire: click the first connector with wire, then the second. Energy flows along the line.',
             '&7Поставьте &eэлектрические коннекторы&7 и соедините их проводом: нажмите проводом по первому, затем по второму. Энергия потечёт по линии.'),
            ('&7A wrench switches a connector to &ePull&7 mode to take energy from blocks of other mods.', '&7Ключом коннектор переключается в режим &eвытягивания&7, чтобы брать энергию из блоков других модов.')]),
    Q('na.motor', [anyof(NA + 'basic_motor', NA + 'advanced_motor', NA + 'reinforced_motor')], [200], title=('&a&lUse: &fMotors', '&a&lПрименение: &fмоторы'), icon=NA + 'basic_motor', deps=['na.start', 'na.wire'], subtitle=('&7Electricity back into rotation', '&7Электричество обратно во вращение'),
      desc=[('&7A motor turns electricity back into rotation. Set its speed with a wrench; redstone switches it off (right-click inverts that).',
             '&7Мотор превращает электричество обратно во вращение. Скорость настраивается ключом, редстоун его выключает (ПКМ инвертирует это).'),
            ('&8&oRotation to electricity to rotation. Physics teachers hate this one trick.', '&8&oВращение в ток, ток во вращение. Учителя физики ненавидят этот трюк.')]),
    Q('na.extension', [anyof(NA + 'basic_motor_extension', NA + 'advanced_motor_extension')], [100], title=('Motor Extension', 'Удлинитель мотора'), icon=NA + 'basic_motor_extension', deps=['na.motor'],
      desc=[('&7Motor overstressed? Put an extension behind it to raise its stress capacity.', '&7Мотор перегружен? Поставьте удлинитель сзади, чтобы повысить выдерживаемую нагрузку.')]),
    Q('na.energiser', [anyof(NA + 'basic_energiser', NA + 'advanced_energiser', NA + 'reinforced_energiser')], [200], title=('&eEnergizer', '&eЭнерджайзер'), icon=NA + 'basic_energiser', deps=['na.motor'],
      desc=[('&7With power and rotation, the Energizer charges items on a depot or belt below it: iron, gold and diamonds become &eovercharged&7.',
             '&7С энергией и вращением энерджайзер заряжает предметы на депо или ленте под собой: железо, золото и алмазы становятся &eперезаряженными&7.')]),
    Q('na.overcharged', [anyof(NA + 'overcharged_iron', NA + 'overcharged_gold', NA + 'overcharged_diamond')], [150], title=('Overcharged', 'Перезаряд'), icon=NA + 'overcharged_iron', deps=['na.energiser'],
      desc=[('&7Overcharged materials make better wires that carry much more energy, and parts for advanced machines.',
             '&7Из перезаряженных материалов делают провода, проводящие намного больше энергии, и детали для продвинутых машин.')]),
    # heat
    Q('na.solar', [anyof(NA + 'basic_solar_heating_plate', NA + 'advanced_solar_heating_plate')], [150], title=('&6&lHeat: &fSolar Plates', '&6&lТепло: &fсолнечные пластины'),
      icon=NA + 'basic_solar_heating_plate', deps=['na.start'], subtitle=('&7Steam without coal', '&7Пар без угля'),
      desc=[('&7Heating plates collect heat from the sun during the day. &eHeat Pipes&7 carry it further.', '&7Нагревательные пластины днём собирают тепло солнца. &eТепловые трубы&7 разносят его дальше.')]),
    Q('na.heater', [item(NA + 'heater')], [200], title=('Boiler Heater', 'Нагреватель котла'), deps=['na.solar'],
      desc=[('&7The heater works like a blaze burner, but runs on heat instead of fuel. Put it under a steam engine boiler: the more heat, the stronger it burns.',
             '&7Нагреватель работает как горелка всполоха, но на тепле вместо топлива. Поставьте его под котёл паровой машины: чем больше тепла, тем жарче.')]),
    Q('na.thorium', [anyof(NA + 'thorium', NA + 'thorium_ore', NA + 'radioactive_thorium')], [100], title=('Thorium', 'Торий'), icon=NA + 'thorium', deps=['na.heater'],
      desc=[('&7Thorium ore lies deep underground. It is the fuel of the nuclear reactor.', '&7Ториевая руда залегает глубоко под землёй. Это топливо для ядерного реактора.')]),
    Q('na.reactor', [item(NA + 'reactor_rod'), item(NA + 'reactor_fuel_acceptor'), item(NA + 'reactor_heat_vent')], [400], shape='pentagon',
      title=('&c&lNuclear: &fReactor', '&c&lАтом: &fреактор'), icon=NA + 'reactor_rod', deps=['na.start', 'na.thorium'], subtitle=('&7A lot of heat, a lot of respect', '&7Много тепла, много уважения'),
      desc=[('&7A reactor is built from &eReactor Rods&7, a &eFuel Inserter&7 for nuclear fuel and a &eHeat Vent&7 that sends the heat into pipes. It makes a huge amount of heat.',
             '&7Реактор собирается из &eреакторных стержней&7, &eзагрузчика топлива&7 для ядерного топлива и &eтеплоотвода&7, который отдаёт тепло в трубы. Тепла он даёт очень много.')]),
    info('na.radiation', ('&cRadiation and Meltdown', '&cРадиация и расплавление'), [
        ('&cThe reactor emits deadly radiation.&7 Wear leather armor nearby or encase it completely in Reactor Casing and Reactor Glass.',
         '&cРеактор излучает смертельную радиацию.&7 Носите рядом кожаную броню или полностью закройте его реакторным корпусом и реакторным стеклом.'),
        ('&cAlways use the heat:&7 a reactor with nowhere to put it ends in a meltdown.', '&cОбязательно расходуйте тепло:&7 реактору некуда его девать — будет расплавление.'),
        ('&8&oCorium is not a building block. Please stop trying.', '&8&oКориум — не строительный блок. Пожалуйста, перестаньте пытаться.')], ['na.reactor'], rewards=(100,)),
]

# ================================================================ Friends of the Wild
FF = 'friendsandfoes:'
NT = 'naturalist:'
VP = 'villagersplus:'
wild = [
    Q('wl.start', [check('Into the wild', 'В дикую природу')], [50], icon=NT + 'capture_net',
      title=('&2&lFriends of the Wild', '&2&lДрузья дикой природы'), subtitle=('&7Golems, bugs, bears and new neighbors', '&7Големы, жуки, медведи и новые соседи'),
      desc=[('&7The world is full of creatures with their own habits. Some help you, some steal from you, and some just want to play hide-and-seek.',
             '&7Мир полон существ со своими привычками. Одни помогают, другие воруют, а третьи просто хотят поиграть в прятки.')]),
    # friends and foes
    info('wl.ff', ('&6&lFriends and Foes', '&6&lДрузья и враги'), [
        ('&7Friends and Foes brings back the mobs that lost the Minecraft mob votes - and gives each of them a job.',
         '&7Friends and Foes возвращает мобов, проигравших голосования Minecraft, и даёт каждому из них работу.')], ['wl.start'],
        subtitle=('&7The mob vote losers strike back', '&7Проигравшие голосование наносят ответный удар')),
    Q('wl.copper_golem', [item('minecraft:copper_block'), item('minecraft:carved_pumpkin'), item('minecraft:lightning_rod')], [150],
      title=('&6Copper Golem', '&6Медный голем'), icon='minecraft:lightning_rod', deps=['wl.ff'],
      desc=[('&7Build a copper golem: a carved pumpkin on a copper block, with a lightning rod on top. It wanders around and presses &ecopper buttons&7 for you.',
             '&7Соберите медного голема: вырезанная тыква на медном блоке, сверху громоотвод. Он бродит вокруг и нажимает за вас &eмедные кнопки&7.'),
            ('&7Over time the golem oxidizes and finally freezes as a statue. Scrape it with an axe to wake it up, wax it with honeycomb to keep it shiny.',
             '&7Со временем голем окисляется и в конце концов застывает статуей. Соскоблите патину топором, чтобы разбудить его, или покройте воском, чтобы он оставался блестящим.')]),
    Q('wl.button', [anyof(FF + 'copper_button', FF + 'exposed_copper_button', FF + 'weathered_copper_button', FF + 'oxidized_copper_button')], [75],
      title=('Copper Button', 'Медная кнопка'), icon=FF + 'copper_button', deps=['wl.copper_golem'],
      desc=[('&7Copper buttons stay pressed longer than wooden ones, and they get longer as they oxidize.', '&7Медные кнопки остаются нажатыми дольше деревянных, и чем сильнее окислены, тем дольше.')]),
    Q('wl.moobloom', [item(FF + 'buttercup')], [75], title=('Moobloom', 'Цветокорова'), icon=FF + 'buttercup', deps=['wl.ff'],
      desc=[('&7A yellow cow covered in buttercups lives in flower forests. Shear it for flowers - bees love it.', '&7Жёлтая корова, покрытая лютиками, живёт в цветочных лесах. Остригите её ради цветов — пчёлы её обожают.')]),
    Q('wl.rascal', [check('Found him!', 'Нашёл!')], [200], icon='minecraft:rail', title=('&dHide and Seek', '&dПрятки'), deps=['wl.ff'],
      desc=[('&7A little Rascal hides in abandoned mineshafts. Find him and he runs off to hide again - catch him three times and he gives you a reward.',
             '&7В заброшенных шахтах прячется маленький проказник. Найдите его — он убежит и спрячется снова. Найдёте трижды — получите награду.'),
            ('&8&oHe always hides in the darkest corner. Bring torches. Lots of torches.', '&8&oОн всегда прячется в самом тёмном углу. Берите факелы. Много факелов.')]),
    Q('wl.totems', [anyof(FF + 'totem_of_freezing', FF + 'totem_of_illusion')], [250], title=('&bNew Totems', '&bНовые тотемы'), icon=FF + 'totem_of_freezing', deps=['wl.ff'],
      desc=[('&7Two new illagers drop two new totems. The &eIceologer&7 drops the Totem of Freezing, the &eIllusioner&7 the Totem of Illusion. Hold them when things go badly.',
             '&7Два новых разбойника роняют два новых тотема. &eЛедолог&7 — тотем заморозки, &eиллюзионист&7 — тотем иллюзий. Держите их, когда дела плохи.')]),
    Q('wl.wildfire', [item(FF + 'wildfire_crown')], [400], shape='pentagon', title=('&c&lCrown of Flames', '&c&lКорона пламени'), icon=FF + 'wildfire_crown', deps=['wl.totems'],
      desc=[('&7The &cWildfire&7, the mother of all blazes, guards the Nether. Defeat her, collect crown fragments and assemble the Wildfire Crown.',
             '&7&cДикий огонь&7, мать всех всполохов, охраняет Незер. Победите её, соберите осколки короны и соедините их в корону дикого огня.')]),
    # naturalist
    Q('wl.net', [item(NT + 'capture_net')], [75], title=('&a&lNaturalist: &fCapture Net', '&a&lNaturalist: &fсачок'), deps=['wl.start'], subtitle=('&7Animals with real habits', '&7Звери с настоящими повадками'),
      desc=[('&7Naturalist fills the world with animals and bugs. The Capture Net catches butterflies and other small critters as items.',
             '&7Naturalist наполняет мир животными и насекомыми. Сачком ловят бабочек и других мелких существ — они становятся предметами.')]),
    Q('wl.butterfly', [anyof(NT + 'butterfly', NT + 'caterpillar', NT + 'chrysalis')], [100], title=('Butterfly Effect', 'Эффект бабочки'), icon=NT + 'butterfly', deps=['wl.net'],
      desc=[('&7Butterflies pollinate flowers and crops, like bees. A caterpillar turns into a chrysalis and then a butterfly - start your own garden colony.',
             '&7Бабочки опыляют цветы и посевы, как пчёлы. Гусеница превращается в куколку, а затем в бабочку — заведите свою садовую колонию.')]),
    Q('wl.snail', [anyof(NT + 'snail_shell', NT + 'snail', NT + 'snail_eggs')], [75], title=('Slow and Steady', 'Тише едешь'), icon=NT + 'snail_shell', deps=['wl.net'],
      desc=[('&7Snails crawl out after rain. They are harmless and very, very slow.', '&7Улитки выползают после дождя. Безобидные и очень, очень медленные.'),
            ('&8&oA snail wins every race against a turtle. Eventually.', '&8&oУлитка обгоняет черепаху в любой гонке. Когда-нибудь.')]),
    Q('wl.hunt', [anyof(NT + 'venison', NT + 'bushmeat', NT + 'antler', NT + 'fur')], [100], title=('Game', 'Дичь'), icon=NT + 'antler', deps=['wl.net'],
      desc=[('&7Deer, boars and other wild game give venison, bushmeat and fur. Deer shed their antlers.', '&7Олени, кабаны и прочая дичь дают оленину, мясо дичи и мех. Олени сбрасывают рога.')]),
    info('wl.bears', ('Beware of Bears', 'Осторожно, медведи'), [
        ('&7Bears sleep in the daytime and love sweet berries and honey. Do not stand between a bear and its berries.',
         '&7Медведи днём спят и обожают сладкие ягоды и мёд. Не стойте между медведем и его ягодами.'),
        ('&7Lions, snakes, alligators and vultures are not here to make friends either.', '&7Львы, змеи, аллигаторы и стервятники тоже пришли не дружить.')], ['wl.hunt']),
    Q('wl.eggs', [anyof(NT + 'duck_egg', NT + 'alligator_egg', NT + 'tortoise_egg', NT + 'ostrich_egg')],
      [100], title=('Egg Hunt', 'Охота за яйцами'), icon=NT + 'duck_egg', deps=['wl.hunt'],
      desc=[('&7Ducks, alligators, tortoises and ostriches lay eggs. Leave them where they are and babies will hatch - but alligators guard their nests.',
             '&7Утки, аллигаторы, черепахи и страусы откладывают яйца. Оставьте их на месте, и вылупятся детёныши, но аллигаторы охраняют свои гнёзда.')]),
    Q('wl.fish', [anyof(NT + 'bass', NT + 'catfish', NT + 'bass_bucket', NT + 'catfish_bucket')], [75], title=('Big Catch', 'Большой улов'), icon=NT + 'catfish', deps=['wl.net'],
      desc=[('&7Bass and catfish live in rivers and swamps. Catfish are big and grumpy.', '&7Окунь и сом живут в реках и болотах. Сомы большие и ворчливые.')]),
    # villagers plus
    Q('wl.villagers', [anyof(VP + 'alchemist_table', VP + 'oak_horticulturist_table', VP + 'occultist_table', VP + 'oceanographer_table')],
      [150], title=('&e&lVillagers Plus: &fNew Jobs', '&e&lVillagers Plus: &fновые профессии'), icon=VP + 'alchemist_table', deps=['wl.start'], subtitle=('&7Four new professions', '&7Четыре новые профессии'),
      desc=[('&7Place a workstation next to an unemployed villager:', '&7Поставьте рабочее место рядом с безработным жителем:'),
            ('&eAlchemist Table&7 - alchemist\n&eHorticulturist Table&7 - horticulturist\n&eOccultist Table&7 - occultist\n&eOceanographer Table&7 - oceanographer',
             '&eстол алхимика&7 — алхимик\n&eстол садовника&7 — садовник\n&eстол оккультиста&7 — оккультист\n&eстол океанографа&7 — океанограф'),
            ('&7Each sells things you cannot easily get otherwise.', '&7Каждый продаёт то, что иначе достать непросто.')]),
]

RING = {'r1': 3.4}
chapter('odds_and_ends', GROUP, 0, SP + 'jar', ('&e Odds and Ends', '&e Всякая всячина'), supp, layout={'r1': 3.6},
        deco=deco((SP + 'textures/item/rope.png', 1.6), (SP + 'textures/item/bomb.png', 1.6)))
chapter('farmers_kitchen', GROUP, 1, FD + 'cooking_pot', ("&6 Farmer's Kitchen", '&6 Кухня фермера'), kitchen, layout=RING,
        deco=deco((FD + 'textures/item/cooking_pot.png', 2.2), (FD + 'textures/item/iron_knife.png', 1.6)))
chapter('tea_time', GROUP, 2, HB + 'tea_kettle', ('&a Tea Time', '&a Чайная церемония'), tea, layout=RING,
        deco=deco((HB + 'textures/item/green_tea_leaf.png', 1.8), (HB + 'textures/item/coffee_beans.png', 1.4)))
chapter('brewery', GROUP, 3, BR + 'beer_mug', ('&6 The Brewery', '&6 Пивоварня'), brewery, layout=RING,
        deco=deco((BR + 'textures/item/beer_mug.png', 2.2), (BR + 'textures/item/hops.png', 1.6)))
chapter('vineyard', GROUP, 4, VN + 'red_wine', ('&5 The Vineyard', '&5 Виноградник'), vinery, layout=RING,
        deco=deco((VN + 'textures/item/red_grape.png', 1.8), (VN + 'textures/item/white_grape.png', 1.6)))
chapter('rest_and_leisure', GROUP, 5, 'comforts:sleeping_bag_red', ('&b Rest and Leisure', '&b Привал и досуг'), leisure, layout={'r1': 3.0})
chapter('create_new_age', TECH, 8, NA + 'generator_coil', ('&b Create: New Age', '&b Create: Новая эра'), newage, layout=RING)
chapter('friends_of_the_wild', EXPLORATION, 6, NT + 'capture_net', ('&2 Friends of the Wild', '&2 Друзья дикой природы'), wild, layout=RING,
        deco=deco((NT + 'textures/item/butterfly.png', 1.6)))

save('cl_quests_craft.json')
print('quests', sum(map(len, (kitchen, brewery, vinery, tea, supp, leisure, newage, wild))), 'strings', len(cl))
