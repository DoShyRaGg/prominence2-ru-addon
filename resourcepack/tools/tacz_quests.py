# Tutorial chapter "firearms" (Tutorials) for TACZ: Refabricated and the gunpacks installed on 2026-11-05.
# Facts come from prominence_patches (tacz_balance.py caps and Ad Astra tiers, the prominence-tacz-scaling
# formula), options.txt key bindings and the gunpack index files (gun ids below).
# usage (from minecraft/): python -X utf8 ru_translation_tools/tacz_quests.py, then quests.py and build.py.
from quest_lib import *

TUTORIALS = '5EA21B61C2E147CB'
GUN = 'tacz:modern_kinetic_gun'


def gun(gid):
    return {'Count': 1, 'id': GUN, 'tag': {'GunId': gid}}


def get_gun(gid, en, ru):
    """Hold a specific gun; weak NBT match because guns also store ammo and attachments."""
    return {'type': 'item', 'item': gun(gid), 'match_nbt': True, 'weak_nbt_match': True, 'title': t(en, ru)}


def any_item(i, en, ru):
    return {'type': 'item', 'item': i, 'match_nbt': False, 'title': t(en, ru)}


TERMINAL = {'Count': 1, 'id': 'tacz:workbench_b', 'tag': {'BlockId': 'zeta:terminal'}}

quests = [
    Q('fa.start', [check('Lock and load', 'Заряжай!')], [50], icon=gun('hamster:colt1873'), shape='hexagon',
      title=('&6&lFirearms', '&6&lОгнестрел'), subtitle=('&7From black powder to plasma', '&7От дымного пороха до плазмы'),
      desc=[('&7Guns here come from &eTimeless and Classics Zero&7 and three gun packs: black-powder relics of the 1870s, revolvers and rifles of the Great War era, and the space arsenal of the Helldivers.',
             '&7Оружие здесь — из мода &eTimeless and Classics Zero&7 и трёх ганпаков: реликвии на дымном порохе 1870-х, револьверы и винтовки эпохи Великой войны и космический арсенал адских десантников.'),
            ('&7Every gun is built at a workbench from ordinary materials. The space guns also need metals from other planets.',
             '&7Любое оружие собирается на верстаке из обычных материалов. Космическому вдобавок нужны металлы с других планет.'),
            ('&8&oGod made man, but Colt made them equal. The boss bars disagree.', '&8&oБог создал людей, а Кольт сделал их равными. Полоски здоровья боссов не согласны.')]),

    # --- basics
    Q('fa.table', [item('tacz:gun_smith_table')], [100], icon='tacz:gun_smith_table', deps=['fa.start'],
      title=('&eGun Smith Table', '&eОружейный верстак'), subtitle=('&7Where every gun begins', '&7С него начинается любое оружие'),
      desc=[('&7Right-click the table to see every gun, attachment and round you can build, sorted into tabs. Missing materials are shown in red. Recipes are also visible in EMI.',
             '&7ПКМ по верстаку открывает список всего оружия, обвесов и патронов по вкладкам. Недостающие материалы подсвечены красным. Рецепты видны и в EMI.'),
            ('&7Costs in this pack were cut down: a revolver takes a dozen iron ingots, not a hundred. Heavy weapons still want diamonds, blaze rods and a netherite ingot or two.',
             '&7Цены в сборке урезаны: револьвер стоит пару десятков железа, а не сотню. Тяжёлому оружию всё ещё нужны алмазы, стержни ифрита и слиток-другой незерита.')]),
    info('fa.controls', ('&bControls', '&bУправление'), [
        ('&eLMB&7 - shoot, &eRMB&7 - aim, &eR&7 - reload, &eG&7 - fire mode, &eZ&7 - attachments (refit), &eC&7 - crawl.',
         '&eЛКМ&7 — выстрел, &eПКМ&7 — прицел, &eR&7 — перезарядка, &eG&7 — режим огня, &eZ&7 — обвесы, &eC&7 — ползти.'),
        ('&eMouse 4&7 - stock bash, &eBackslash&7 - use a block while holding a gun, &eEnd&7 - unload, &e0&7 - inspect, &eHome&7 - scope zoom.',
         '&eКнопка мыши 4&7 — удар прикладом, &eобратная косая черта&7 — взаимодействие с блоком с оружием в руках, &eEnd&7 — разрядить, &e0&7 — осмотреть, &eHome&7 — кратность прицела.'),
        ('&7The combat roll moved to &eLeft Alt&7. Everything can be rebound in Controls.',
         '&7Кувырок перенесён на &eлевый Alt&7. Всё можно переназначить в настройках управления.')], ['fa.start']),
    info('fa.scaling', ('&cBullets and Stats', '&cПули и характеристики'), [
        ('&7Bullet and explosion damage grows with your &eRanged Damage&7 attribute - the same one that boosts bows: archer armor, talents, rings.',
         '&7Урон пуль и взрывов растёт от атрибута &eурон дальнего боя&7 — того же, что усиливает луки: броня лучника, таланты, кольца.'),
        ('&7Every point of it adds about &e+118%%&7 of the gun\'s base damage. Headshots hit harder still.',
         '&7Каждая единица атрибута добавляет примерно &e+118%%&7 к базовому урону ствола. В голову — ещё больнее.'),
        ('&8&oA rifle in the hands of an archer is a very different rifle.', '&8&oВинтовка в руках лучника — совсем другая винтовка.')], ['fa.start']),
    info('fa.skills', ('&dWeapon Mastery', '&dОружейное мастерство'), [
        ('&7The skill menu (&eN&7) has a tree for every class of gun: pistols, SMGs, shotguns, rifles, sniper rifles, machine guns and launchers.',
         '&7В меню навыков (&eN&7) есть дерево для каждого класса оружия: пистолеты, пистолеты-пулемёты, дробовики, винтовки, снайперские винтовки, пулемёты и гранатомёты.'),
        ('&7A tree levels up only from kills with a gun of its class, and its perks only work with that class. Each tree has three branches, and every branch ends with a choice of two final skills.',
         '&7Дерево растёт только от убийств оружием своего класса, и его перки работают только с этим классом. В каждом дереве три ветки, и каждая заканчивается выбором из двух финальных навыков.')], ['fa.scaling']),

    info('fa.loot', ('&6Finders Keepers', '&6Кто нашёл — того и ствол'), [
        ('&7Old guns turn up in chests, and each kind of place has its own: revolvers and hunting rifles in village houses and cabins, rifles and bayonets at blacksmiths, Mausers and Mosins in pillager outposts and forts.',
         '&7Старое оружие попадается в сундуках, и у каждого места своё: револьверы и охотничьи винтовки — в деревенских домах и хижинах, винтовки и штыки — у кузнецов, «маузеры» и «мосинки» — в аванпостах разбойников и фортах.'),
        ('&7Shipwrecks and treasure hold Colt revolvers and flare guns, desert and jungle temples hold black-powder relics, mines hold shotguns and flares, taverns hold revolvers.',
         '&7На затонувших кораблях и в кладах — кольты и ракетницы, в храмах пустыни и джунглей — реликвии на дымном порохе, в шахтах — дробовики и сигнальные ракеты, в тавернах — револьверы.'),
        ('&7Strongholds, mansions and ancient cities hide the rarest pieces: one-of-a-kind guns like the Witch\'s Wrath, Mikey\'s revolvers and the Parabellum MG - they cannot be crafted at all. The deepest treasure rooms (ancient cities, End cities, bastions) may even hold a wonder weapon. Guns are found unloaded, with a handful of their own rounds.',
         '&7Крепости, особняки и древние города прячут самое редкое: именные стволы вроде «Гнева ведьмы», револьверов Майки и пулемёта «Парабеллум» — их не скрафтить вообще. В самых глубоких сокровищницах (древние города, города Края, бастионы) может лежать даже чудо-оружие. Оружие находят незаряженным, но с горстью своих патронов.'),
        ('&7Guns lie on top of a chest\'s usual loot, never instead of it. Armories and treasure rooms are the best bet; barrels and supply crates of forts, camps and ships mostly hold ammo.',
         '&7Оружие лежит вместе с обычным содержимым сундука, а не вместо него. Чаще всего оно в оружейных и сокровищницах, а в бочках и ящиках с припасами фортов, лагерей и кораблей — в основном патроны.')], ['fa.start']),

    # --- ammo and attachments
    Q('fa.ammo', [any_item('tacz:ammo', 'Any ammo', 'Любые патроны')], [75], icon='tacz:ammo', deps=['fa.table'],
      title=('&eAmmunition', '&eБоеприпасы'), subtitle=('&7Every calibre has its own rounds', '&7У каждого калибра свои патроны'),
      desc=[('&7Each gun takes one calibre - look at its tooltip. Rounds come in batches: pistol cartridges by the dozens, rockets one at a time.',
             '&7Каждое оружие ест свой калибр — он указан в подсказке. Патроны делаются партиями: пистолетные десятками, ракеты поштучно.'),
            ('&7Short of gunpowder? Mix it yourself: &e2 ash + charcoal + sulfur&7 (3 gunpowder), &e2 saltpeter + charcoal + sulfur&7 (4), or before you find sulfur &e2 ash + charcoal + blaze powder&7 (2). A Create mixer gives one more per batch. Ash falls from burnt blocks and campfires.',
             '&7Не хватает пороха? Смешайте сами: &e2 золы + древесный уголь + сера&7 (3 пороха), &e2 селитры + уголь + сера&7 (4), а пока серы нет — &e2 золы + уголь + огненный порошок&7 (2). Миксер Create даёт на одну штуку больше. Зола остаётся от сгоревших блоков и костров.')]),
    Q('fa.box', [item('tacz:ammo_box')], [75], icon='tacz:ammo_box', deps=['fa.ammo'],
      title=('Ammo Box', 'Патронный ящик'), desc=[('&7Holds a large stock of one calibre and feeds the gun straight from your inventory.',
                                                    '&7Хранит большой запас одного калибра и подаёт патроны прямо из инвентаря.')]),
    Q('fa.attach', [any_item('tacz:attachment', 'Any attachment', 'Любой обвес')], [75], icon='tacz:attachment', deps=['fa.table'],
      title=('&dAttachments', '&dОбвесы'), subtitle=('&7Scopes, grips, bayonets', '&7Прицелы, рукояти, штыки'),
      desc=[('&7Hold a gun and press &eZ&7 to open the refit screen. Scopes, grips, muzzles, magazines and bayonets each change recoil, spread, capacity or damage.',
             '&7Возьмите оружие и нажмите &eZ&7 — откроется экран обвесов. Прицелы, рукояти, дульные насадки, магазины и штыки меняют отдачу, разброс, ёмкость или урон.')]),

    # --- eras
    Q('fa.antique', [get_gun('antiques:gew71', 'Mauser Gewehr M1871', 'Винтовка Маузера M1871')], [150], icon=gun('antiques:gew71'), deps=['fa.table'],
      title=('&6Black Powder', '&6Дымный порох'), subtitle=('&7Relics and Antiques', '&7Реликвии и антиквариат'),
      desc=[('&7Single-shot breechloaders of the 1870s: slow to reload, but one round hits like a hammer. Cheap to build - iron blocks and wood.',
             '&7Однозарядные казнозарядные винтовки 1870-х: перезаряжаются долго, зато каждый выстрел бьёт как молот. Дёшевы — железные блоки и дерево.')]),
    Q('fa.revolver', [get_gun('hamster:colt1873', 'Colt M1873 Peacemaker', 'Кольт M1873 «Миротворец»')], [150], icon=gun('hamster:colt1873'), deps=['fa.antique'],
      title=('&6The Peacemaker', '&6«Миротворец»'), subtitle=('&7Gunpowder Revolution', '&7Пороховая революция'),
      desc=[('&7Revolvers, lever-action Winchesters and the first bolt-action rifles. This pack also has its own &eOld Workbench&7 with a gun archive.',
             '&7Револьверы, рычажные «винчестеры» и первые магазинные винтовки. У этого пака свой &eСтарый верстак&7 с оружейным архивом.')]),
    Q('fa.great_war', [get_gun('hamster:madsen', 'Madsen light machine gun', 'Ручной пулемёт Мадсена')], [250], icon=gun('hamster:madsen'), deps=['fa.revolver'],
      title=('&6The Great War', '&6Великая война'), shape='pentagon',
      desc=[('&7Machine guns, trench shotguns and the first submachine guns. They need redstone, chains and a netherite ingot - the price of sustained fire.',
             '&7Пулемёты, окопные дробовики и первые пистолеты-пулемёты. Им нужны редстоун, цепи и слиток незерита — цена непрерывного огня.')]),
    Q('fa.modern', [get_gun('tacz:ak47', 'AK-47', 'АК-47')], [200], icon=gun('tacz:ak47'), deps=['fa.table'],
      title=('&7Modern Arms', '&7Современное оружие'), subtitle=('&7The TACZ standard set', '&7Стандартный набор TACZ'),
      desc=[('&7TACZ\'s own arsenal: Glocks, AKs, M4s, AWPs and an RPG-7. Out of place in a dark fantasy world? Perhaps. Effective? Definitely.',
             '&7Собственный арсенал TACZ: «глоки», АК, M4, AWP и РПГ-7. Не к месту в тёмном фэнтези? Возможно. Эффективно? Безусловно.')]),

    # --- space tier (Ad Astra metals, Prominence_tacz_balance.zip)
    Q('fa.terminal', [{'type': 'item', 'item': TERMINAL, 'match_nbt': True, 'weak_nbt_match': True,
                       'title': t('Super Earth Wireless Terminal', 'Беспроводной терминал Суперземли')}], [200],
      icon=TERMINAL, deps=['fa.table'], title=('&bSuper Earth Terminal', '&bТерминал Суперземли'),
      subtitle=('&7For managed democracy', '&7Во имя управляемой демократии'),
      desc=[('&7The workbench of the Helldivers arsenal. Its frame is made of &edesh plates&7 - you will have to reach the &eMoon&7 first (Ad Astra).',
             '&7Верстак арсенала адских десантников. Его корпус — из &eдеш-пластин&7, так что сначала придётся слетать на &eЛуну&7 (Ad Astra).'),
            ('&7Every Helldivers gun and attachment also needs space metal on top of the usual materials.', '&7Каждому стволу и обвесу десантников, помимо обычных материалов, нужен космический металл.')]),
    Q('fa.desh', [item('ad_astra:desh_ingot', 6), get_gun('zeta:p4', 'P-4 Senator', 'P-4 «Сенатор»')], [250],
      icon=gun('zeta:p4'), deps=['fa.terminal'], title=('&eDesh: Sidearms', '&eДеш: личное оружие'),
      desc=[('&7Pistols and submachine guns need &edesh ingots&7 from the Moon: 6 for a pistol, 8 for an SMG.',
             '&7Пистолетам и пистолетам-пулемётам нужны &eдеш-слитки&7 с Луны: 6 на пистолет, 8 на пистолет-пулемёт.'),
            ('&7Helldivers attachments - scopes, muzzles, grips, lasers - take &e2 desh plates&7 each. Many of them fit ordinary guns too. The strongest SUP modules take &e2 calorite plates&7 instead.',
             '&7Обвесам десантников — прицелам, дульным насадкам, рукоятям, лазерам — нужно по &e2 деш-пластины&7. Многие из них подходят и к обычному оружию. Самым мощным модулям SUP вместо этого нужно &e2 калоритовые пластины&7.')]),
    Q('fa.ostrum', [item('ad_astra:ostrum_ingot', 8), get_gun('zeta:br_14', 'BR-14 Adjudicator', 'BR-14 «Арбитр»')], [400],
      icon=gun('zeta:br_14'), deps=['fa.desh'], title=('&cOstrum: Rifles', '&cОструм: винтовки'),
      desc=[('&7Assault rifles, lasers, plasma, shotguns and snipers need &eostrum&7 from Mars: 8 ingots, 10 for a sniper rifle.',
             '&7Штурмовым винтовкам, лазерам, плазме, дробовикам и снайперкам нужен &eострум&7 с Марса: 8 слитков, снайперке — 10.')]),
    Q('fa.calorite', [item('ad_astra:calorite_ingot', 10), get_gun('zeta:las98', 'LAS-98 Laser Cannon', 'Лазерная пушка LAS-98')], [600],
      icon=gun('zeta:las98'), deps=['fa.ostrum'], shape='pentagon', title=('&4Calorite: Support Weapons', '&4Калорит: оружие поддержки'),
      desc=[('&7Machine guns, autocannons, rocket launchers and the laser cannon need 10 &ecalorite&7 ingots from Venus.',
             '&7Пулемётам, автопушкам, ракетомётам и лазерной пушке нужно 10 слитков &eкалорита&7 с Венеры.'),
            ('&8&oBurn in the light of Democracy!', '&8&oСгори в свете Демократии!')]),

    # --- Create automation (prominence_tacz compacting recipes)
    Q('fa.create', [item('create:mechanical_press'), item('create:basin')], [200], icon='create:mechanical_press', deps=['fa.ammo'],
      title=('&6Ammo Factory', '&6Патронный завод'), subtitle=('&7Create makes it cheaper', '&7С Create дешевле'),
      desc=[('&7Every round can also be pressed in a &ebasin&7 under a &emechanical press&7: put in &ecopper or iron sheets&7 instead of ingots plus the gunpowder, and you get &e50%% more&7 rounds than at the workbench.',
             '&7Любые патроны можно прессовать в &eчаше&7 под &eмеханическим прессом&7: вместо слитков кладите &eмедные или железные листы&7 и порох — патронов выйдет на &e50%% больше&7, чем на верстаке.'),
            ('&7Rockets, shells and other heavy rounds need a heated basin - put a &eblaze burner&7 under it.',
             '&7Ракетам, снарядам и прочим тяжёлым боеприпасам нужна нагретая чаша — поставьте под неё &eгорелку ифрита&7.')]),

    Q('fa.master', [check('Armory complete', 'Арсенал собран')], [1000], icon=gun('zeta:m1000'), deps=['fa.calorite', 'fa.great_war'],
      shape='gear', title=('&6&lQuartermaster', '&6&lКвартирмейстер'),
      desc=[('&7From a Mauser of 1871 to a laser cannon. Whatever comes out of the dark next, you have something for it.',
             '&7От «маузера» 1871 года до лазерной пушки. Что бы ни вылезло из тьмы в следующий раз — у вас найдётся, чем ответить.')]),
]

chapter('firearms', TUTORIALS, 8, gun('hamster:colt1873'), ('&6 Firearms', '&6 Огнестрел'), quests, layout={'r1': 3.4})
save('cl_quests_tacz.json')
