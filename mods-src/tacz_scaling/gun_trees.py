# gun_trees.py [--no-art]: generate one Pufferfish's Skills tree per TACZ weapon class (pistol, smg, shotgun, rifle,
# sniper, mg, rpg). Each tree levels only from kills with a gun of its class and its perks only touch that class.
# Writes:
#   config/puffish_skills/categories/guns_<class>/{category,definitions,skills,connections,experience}.json
#   config/puffish_skills/config.json  (guns_* tabs right after "prom"; removes the old single "firearms" tab)
#   resources/assets/prominence/{lang,textures/skill,textures/mob_effect,textures/gui}  (then run build.py)
# Node effects are attributes prominence:<class>_<stat> registered in GunAttrs.java and applied in GunPerks.java.
# XP filter: the prominence:gun_<class> item-stack operation from SkillsCompat.java.
# Icons are cut from TACZ's built-in default gun pack (made on the player's machine by the addon core, see make_icons);
# backgrounds are drawn procedurally with art/pngio.py (ours, shipped).
import json, math, os, random, shutil, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'art'))
import pngio  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'scripts'))
import icon_glyphs  # noqa: E402

CAT_ROOT = os.path.join(MC, 'config', 'puffish_skills', 'categories')
ASSETS = os.path.join(HERE, 'resources', 'assets', 'prominence')
NS = 'prominence'
POINTS = 8                      # points per tree: root + two full branches + one more node
XP_CURVE = '100 * 1.3 ^ (level)'  # ~2400 XP to max a tree, same kill formula as the main tree

# ------------------------------------------------------------------ stats: glyph, text, kind
# kind: reduce (positive value = less of it, shown as -X%), add (+X%), chance (X%), count (+N), abs (+N.N), flag (text only)
STATS = {
    'spread': ('牢', 'разброса', 'reduce'),
    'hip_spread': ('牢', 'разброса от бедра', 'reduce'),
    'move_spread': ('牢', 'разброса в движении', 'reduce'),
    'ads': ('牢', 'к времени прицеливания', 'reduce'),
    'rpm': ('籠', 'к скорострельности', 'add'),
    'headshot': ('磊', 'к урону в голову', 'add'),
    'armor_pierce': ('磊', 'к пробитию брони', 'add'),
    'range': ('凌', 'к дальности без потери урона', 'add'),
    'velocity': ('凌', 'к скорости пули', 'add'),
    'pierce': ('磊', 'к числу целей, пробиваемых пулей', 'count'),
    'knockback': ('牢', 'к силе отбрасывания', 'abs'),
    'weight': ('牢', 'к замедлению от веса оружия', 'reduce'),
    'explosion_radius': ('凌', 'к радиусу взрывов', 'add'),
    'ignite': ('鹿', 'Попадания §fподжигают§7 цели', 'flag'),
    'recoil': ('牢', 'отдачи', 'reduce'),
    'damage': ('凌', 'к урону', 'add'),
    'damage_full_hp': ('凌', 'к урону по целям с полным здоровьем', 'add'),
    'damage_far': ('凌', 'к урону по целям дальше 30 блоков', 'add'),
    'damage_close': ('凌', 'к урону по целям ближе 6 блоков', 'add'),
    'damage_burning': ('凌', 'к урону по горящим целям', 'add'),
    'damage_body': ('凌', 'к урону при попадании не в голову', 'add'),
    'damage_low_hp': ('凌', 'к урону по целям с запасом здоровья ниже 30%', 'add'),
    'explosion_damage': ('凌', 'к урону взрывов', 'add'),
    'ammo_save': ('鹿', 'шанс не потратить патрон', 'chance'),
    'headhunter': ('鹿', 'Убийство в голову: §f+1 патрон§7 в магазин и §fСкорость I§7 на 4 с', 'flag'),
    'frenzy': ('鹿', 'Убийство: §f+6%§7 к урону огнестрела на 8 с, до §f5§7 раз', 'flag'),
    'suppress': ('鹿', 'Попадание: §fМедлительность I§7 на 1 с', 'flag'),
    'lifesteal': ('鹿', 'урона восстанавливает здоровье (до 3 сердец за попадание)', 'chance'),
    'crit': ('磊', 'шанс критического выстрела (§f×1.5§7 урона)', 'chance'),
}
STAT_RU = {  # attribute display names
    'spread': 'снижение разброса', 'hip_spread': 'снижение разброса от бедра', 'move_spread': 'снижение разброса в движении',
    'ads': 'ускорение прицеливания', 'rpm': 'скорострельность', 'headshot': 'урон в голову', 'armor_pierce': 'пробитие брони',
    'range': 'дальность', 'velocity': 'скорость пули', 'pierce': 'пробиваемые цели', 'knockback': 'отбрасывание',
    'weight': 'снижение веса', 'explosion_radius': 'радиус взрывов', 'ignite': 'поджог', 'recoil': 'снижение отдачи',
    'damage': 'урон', 'damage_full_hp': 'урон по целым', 'damage_far': 'урон издали', 'damage_close': 'урон в упор',
    'damage_burning': 'урон по горящим', 'damage_body': 'урон не в голову', 'damage_low_hp': 'добивание',
    'explosion_damage': 'урон взрывов', 'ammo_save': 'сбережение патронов', 'headhunter': 'охотник за головами',
    'frenzy': 'боевой раж', 'suppress': 'подавление', 'lifesteal': 'вампиризм', 'crit': 'крит. выстрел',
}
CLASS_RU = {'gun': 'Огнестрел', 'pistol': 'Пистолеты', 'smg': 'ПП', 'shotgun': 'Дробовики', 'rifle': 'Винтовки',
            'sniper': 'Снайперские', 'mg': 'Пулемёты', 'rpg': 'Гранатомёты'}
G_FATE, G_SPEC, G_DMG = '壟', '鹿', '凌'


def pct(v):
    s = ('%.0f' % abs(v * 100))
    return s + '%'


def stat_line(stat, v):
    glyph, text, kind = STATS[stat]
    good = v > 0
    if kind == 'reduce':
        val = ('-' if v > 0 else '+') + pct(v)
    elif kind == 'add':
        val = ('+' if v > 0 else '-') + pct(v)
    elif kind == 'chance':
        val = pct(v)
    elif kind == 'count':
        val = '%+d' % round(v)
    elif kind == 'abs':
        val = '%+.1f' % v
    else:
        return '§f%s §7%s' % (glyph, text)
    return '§f%s %s%s §7%s' % (glyph, '§2' if good else '§c', val, text)


# ------------------------------------------------------------------ the trees
# class: tab title, tab icon, background sprite, glow colour, title colour,
#        root node, branches [(node1, node2, final1, final2), x3]; node = (name, icon, intro, [(stat, value)...])
G, A, AM = 'gun/slot/', 'attachment/slot/', 'ammo/slot/'
TREES = {
    'pistol': ('Пистолеты', G + 'deagle', G + 'deagle', (96, 64, 30), '§e',
               ('Пистолетное дело', G + 'm1911', 'Основы стрельбы из пистолета.', [('damage', .05), ('ads', .10)]),
               [(('Твёрдая кисть', A + 'laser_compact_slot', 'Ровный хват одной рукой.', [('spread', .15)]),
                 ('Точный выстрел', A + 'sight_acro_pistol', 'Пуля идёт туда, куда смотрит мушка.', [('headshot', .15)]),
                 ('Дуэлянт', G + 'rhino357', 'Один точный выстрел решает дуэль. Темп стрельбы ниже.',
                  [('crit', .15), ('damage_full_hp', .10), ('rpm', -.10)]),
                 ('Охотник за головами', G + 'deagle_golden', 'Меткие убийства подпитывают охоту. Попадания не в голову слабее.',
                  [('headhunter', 1), ('headshot', .10), ('damage_body', -.10)])),
                (('Быстрые руки', G + 'glock_17', 'Спуск будто нажимается сам.', [('rpm', .08)]),
                 ('От бедра', G + 'm9a4', 'Не нужно целиться, чтобы попасть.', [('hip_spread', .25)]),
                 ('Ковбой', G + 'taurus500', 'Веер выстрелов от бедра. Дальние цели даются хуже.',
                  [('rpm', .15), ('hip_spread', .25), ('range', -.25)]),
                 ('Уличный боец', G + 'b93r_slot', 'Короткая дистанция — ваша стихия. Дальние цели почти не страдают.',
                  [('damage_close', .25), ('recoil', .30), ('damage_far', -.25)])),
                (('Лёгкий ствол', A + 'sight_fastfire_pistol', 'Отдача почти не чувствуется.', [('recoil', .15)]),
                 ('Добивание', G + 'cz75', 'Раненый враг не уйдёт.', [('damage_low_hp', .20)]),
                 ('Последний патрон', G + 'p320', 'Каждое попадание придаёт сил. Урон чуть ниже.',
                  [('lifesteal', .05), ('damage_low_hp', .10), ('damage', -.10)]),
                 ('Счастливчик', G + 'taurus943', 'Удача любит смелых. Выстрелы в голову слабее.',
                  [('ammo_save', .20), ('crit', .05), ('headshot', -.15)]))]),
    'smg': ('Пистолеты-пулемёты', G + 'vector45', G + 'vector45', (96, 56, 26), '§6',
            ('Скорострел', G + 'uzi', 'Основы стрельбы очередями.', [('damage', .05), ('hip_spread', .10)]),
            [(('Темп', G + 'hk_mp5a5', 'Быстрее спуск, быстрее затвор.', [('rpm', .06)]),
              ('Контроль отдачи', A + 'muzzle_compensator_trident', 'Ствол не уводит после очереди.', [('recoil', .20)]),
              ('Свинцовый шквал', G + 'vector45', 'Стена огня на короткой дистанции. Дальние цели даются хуже.',
               [('rpm', .12), ('ammo_save', .10), ('range', -.25)]),
              ('Боевой раж', G + 'p90', 'Каждое убийство разжигает азарт, но первый выстрел даётся хуже.',
               [('frenzy', 1), ('damage_full_hp', -.15)])),
             (('Налегке', A + 'stock_hk_slim_line', 'Оружие почти не сковывает движений.', [('weight', .30)]),
              ('Стрельба на ходу', A + 'grip_cqr', 'Точный огонь без остановки.', [('move_spread', .30)]),
              ('Призрак', G + 'ump45', 'Стреляет на бегу и вскидывает оружие мгновенно. Выстрелы в голову слабее.',
               [('move_spread', .30), ('ads', .25), ('headshot', -.15)]),
              ('Налётчик', A + 'bayonet_m9', 'Врывается в ближний бой и выходит из него живым. Дальние цели почти не страдают.',
               [('damage_close', .25), ('lifesteal', .03), ('damage_far', -.30)])),
             (('Бережливость', A + 'extended_mag_2', 'Ни одного лишнего патрона.', [('ammo_save', .10)]),
              ('Добивание', A + 'bayonet_6h3', 'Раненый враг не уйдёт.', [('damage_low_hp', .20)]),
              ('Подавитель', A + 'muzzle_silencer_phantom_s1', 'Плотный огонь прижимает врага к земле. Темп чуть ниже.',
               [('suppress', 1), ('spread', .10), ('rpm', -.08)]),
              ('Хищник', A + 'ammo_mod_hp', 'Добивает раненых точными очередями. Отдача сильнее.',
               [('damage_low_hp', .20), ('headshot', .15), ('recoil', -.20)]))]),
    'shotgun': ('Дробовики', G + 'm870', G + 'm870', (100, 42, 24), '§c',
                ('Картечь', G + 'm870', 'Основы стрельбы из дробовика.', [('damage', .05), ('damage_close', .10)]),
                [(('Кучность', A + 'muzzle_choke_sg', 'Дробь летит плотнее.', [('spread', .15)]),
                  ('В упор', G + 'db_short', 'Дробовик раскрывается на короткой дистанции.', [('damage_close', .20)]),
                  ('Мясник', G + 'spas_12', 'Каждый выстрел в упор придаёт сил. Дальние цели почти не страдают.',
                   [('damage_close', .25), ('lifesteal', .05), ('damage_far', -.40)]),
                  ('Ураган', G + 'aa12', 'Автоматический дробовик в руках мастера. Дробь летит шире.',
                   [('rpm', .15), ('recoil', .25), ('spread', -.20)])),
                 (('Останавливающее действие', A + 'muzzle_duckbill_sg', 'Попадание сбивает врага с шага.', [('knockback', .30)]),
                  ('Тяжёлая дробь', A + 'ammo_mod_fmj', 'Крупная дробь пробивает броню.', [('armor_pierce', .10)]),
                  ('Таран', G + 'm1014', 'Отбрасывает и прижимает врагов. Темп ниже.',
                   [('knockback', .50), ('suppress', 1), ('rpm', -.10)]),
                  ('Пулевой патрон', A + 'ammo_mod_slug', 'Пуля вместо дроби: дальше и сквозь броню. В упор слабее.',
                   [('range', .50), ('armor_pierce', .15), ('damage_close', -.15)])),
                 (('Бережливость', A + 'shotgun_extended_mag_2', 'Лишний патрон в трубчатом магазине.', [('ammo_save', .10)]),
                  ('Добивание', G + 'db_long', 'Раненый враг не уйдёт.', [('damage_low_hp', .20)]),
                  ('Драконье дыхание', A + 'ammo_mod_i', 'Зажигательная дробь поджигает цель. Без огня урон чуть ниже.',
                   [('ignite', 1), ('damage_burning', .20), ('damage', -.10)]),
                  ('Боевой раж', A + 'muzzle_brake_mastiff_sg', 'Каждое убийство разжигает азарт, но первый выстрел даётся хуже.',
                   [('frenzy', 1), ('damage_full_hp', -.15)]))]),
    'rifle': ('Винтовки', G + 'ak47', G + 'ak47', (72, 66, 36), '§a',
              ('Строевая подготовка', G + 'm16a4', 'Основы стрельбы из винтовки.', [('damage', .05), ('recoil', .10)]),
              [(('Контроль отдачи', A + 'muzzle_brake_cyclone_d2', 'Ствол не уводит после очереди.', [('recoil', .15)]),
                ('Темп огня', G + 'm4a1', 'Быстрее спуск, быстрее затвор.', [('rpm', .06)]),
                ('Штурмовик', G + 'ak47', 'Мастер автоматического огня. Дальние цели даются хуже.',
                 [('rpm', .10), ('recoil', .20), ('range', -.20)]),
                ('Подавление', G + 'g36k', 'Плотный огонь прижимает врага. Выстрелы в голову слабее.',
                 [('suppress', 1), ('ammo_save', .10), ('headshot', -.15)])),
               (('Твёрдая рука', A + 'grip_vertical_ranger', 'Ровный хват и спокойное дыхание.', [('spread', .15)]),
                ('Точка попадания', A + 'scope_acog_ta31', 'Вы знаете, куда целиться.', [('headshot', .15)]),
                ('Марксман', G + 'mk14', 'Точный огонь на дальней дистанции. Темп ниже.',
                 [('damage_far', .20), ('ads', .20), ('rpm', -.15)]),
                ('Первый выстрел', G + 'fn_fal', 'Первая пуля решает исход боя. От бедра стрелять сложнее.',
                 [('damage_full_hp', .30), ('headshot', .10), ('hip_spread', -.40)])),
               (('Налегке', A + 'stock_tactical_ar', 'Винтовка почти не сковывает движений.', [('weight', .25)]),
                ('Бронебойные патроны', AM + '556x45', 'Пуля, которую не остановит броня.', [('armor_pierce', .10)]),
                ('Бронебой', G + 'scar_h', 'Пули прошивают броню и строй врагов. Темп ниже.',
                 [('armor_pierce', .20), ('pierce', 1), ('rpm', -.10)]),
                ('Ветеран', G + 'hk416d', 'Стреляет на ходу и восстанавливается в бою. Урон чуть ниже.',
                 [('move_spread', .30), ('lifesteal', .03), ('damage', -.05)]))]),
    'sniper': ('Снайперские винтовки', G + 'ai_awp', G + 'kar98', (34, 56, 82), '§b',
               ('Снайперская школа', G + 'm700', 'Основы стрельбы из снайперской винтовки.', [('damage', .05), ('headshot', .10)]),
               [(('Дыхание', A + 'scope_lpvo_1_6', 'Задержка дыхания перед выстрелом.', [('spread', .15)]),
                 ('Холодный расчёт', AM + '338', 'Чем дальше цель, тем вернее выстрел.', [('damage_far', .15)]),
                 ('Снайпер', G + 'ai_awp', 'Один выстрел — одна цель. Оружие стреляет реже, а огонь от бедра небрежен.',
                  [('headshot', .35), ('armor_pierce', .15), ('rpm', -.15), ('hip_spread', -.50)]),
                 ('Охотник за головами', G + 'm95', 'Меткие убийства подпитывают охоту. Попадания не в голову слабее.',
                  [('headhunter', 1), ('headshot', .15), ('damage_body', -.15)])),
                (('Дальнобой', A + 'scope_standard_8x', 'Пристрелка на большие дистанции.', [('range', .30), ('velocity', .15)]),
                 ('Сквозное ранение', A + 'ammo_mod_fmj', 'Пуля проходит навылет и находит следующую цель.', [('pierce', 1)]),
                 ('Бронебой', G + 'm107', 'Пули прошивают броню и строй врагов. Прицеливание медленнее.',
                  [('armor_pierce', .25), ('pierce', 1), ('ads', -.20)]),
                 ('Крупный калибр', AM + '50bmg', 'Тяжёлая пуля сбивает с ног. Темп ниже.',
                  [('damage', .15), ('knockback', .30), ('rpm', -.15)])),
                (('Быстрый прицел', A + 'scope_hamr_slot', 'Вскинуть винтовку — дело мгновения.', [('ads', .25)]),
                 ('Первый выстрел', G + 'kar98', 'Первая пуля решает исход боя.', [('damage_full_hp', .25)]),
                 ('Призрак', A + 'muzzle_silencer_vulture', 'Бьёт из засады и редко промахивается. Раненых добивает хуже.',
                  [('damage_full_hp', .25), ('crit', .10), ('damage_low_hp', -.15)]),
                 ('Скорострел', G + 'sks_tactical', 'Самозарядная винтовка в руках мастера. Выстрелы в голову слабее.',
                  [('rpm', .15), ('recoil', .30), ('headshot', -.20)]))]),
    'mg': ('Пулемёты', G + 'm249', G + 'm249', (80, 56, 42), '§9',
           ('Пулемётный расчёт', G + 'rpk', 'Основы стрельбы из пулемёта.', [('damage', .05), ('weight', .15)]),
           [(('Контроль отдачи', A + 'muzzle_brake_pioneer', 'Пулемёт не уводит после длинной очереди.', [('recoil', .15)]),
             ('Бесконечная лента', A + 'light_extended_mag_2', 'Лента кончается позже, чем кажется.', [('ammo_save', .10)]),
             ('Пулемётчик', G + 'minigun', 'Длинные очереди без остановки. Выстрелы в голову — не ваше.',
              [('ammo_save', .15), ('rpm', .08), ('headshot', -.30)]),
             ('Подавление', G + 'm249', 'Плотный огонь прижимает врага к земле. Первый выстрел даётся хуже.',
              [('suppress', 1), ('spread', .15), ('damage_full_hp', -.10)])),
            (('Налегке', A + 'oem_stock_light', 'Пулемёт почти не сковывает движений.', [('weight', .25)]),
             ('Стрельба на ходу', A + 'grip_vertical_military', 'Точный огонь без остановки.', [('move_spread', .30)]),
             ('Штурмовой пулемёт', G + 'fn_evolys', 'Пулемёт как автомат: на бегу и с плеча. Дальние цели даются хуже.',
              [('move_spread', .30), ('ads', .25), ('range', -.20)]),
             ('Танк', AM + '762x54', 'Стоит под огнём и не падает. Темп ниже.',
              [('lifesteal', .03), ('knockback', .20), ('rpm', -.08)])),
            (('Тяжёлый патрон', AM + '762x39', 'Пуля, которую не остановит броня.', [('armor_pierce', .10)]),
             ('Сквозное ранение', A + 'ammo_mod_fmj', 'Пуля проходит навылет.', [('pierce', 1)]),
             ('Бронебой', AM + '50bmg', 'Пули прошивают броню и строй врагов. Отдача сильнее.',
              [('armor_pierce', .20), ('pierce', 1), ('recoil', -.20)]),
             ('Боевой раж', A + 'ammo_mod_hp', 'Каждое убийство разжигает азарт, но первый выстрел даётся хуже.',
              [('frenzy', 1), ('damage_full_hp', -.15)]))]),
    'rpg': ('Гранатомёты', G + 'rpg7', G + 'rpg7', (110, 52, 18), '§d',
            ('Подрывник', G + 'rpg7', 'Основы обращения с гранатомётом.', [('explosion_damage', .10), ('velocity', .10)]),
            [(('Взрывчатка', A + 'ammo_mod_he', 'Больше заряда в каждом снаряде.', [('explosion_damage', .15)]),
              ('Ударная волна', AM + '40mm', 'Взрыв накрывает больше врагов.', [('explosion_radius', .15)]),
              ('Артиллерист', AM + 'rpg_rocket', 'Мастер разрушения. Прицеливание медленнее.',
               [('explosion_damage', .25), ('explosion_radius', .20), ('ads', -.20)]),
              ('Термобарический заряд', A + 'ammo_mod_i', 'Огромный радиус и поджог прямым попаданием. Снаряд летит медленнее.',
               [('explosion_radius', .30), ('ignite', 1), ('velocity', -.20)])),
             (('Быстрая наводка', A + 'sight_552', 'Вскинуть трубу — дело мгновения.', [('ads', .25)]),
              ('Скорость снаряда', AM + '20x82', 'Снаряд летит быстрее и точнее.', [('velocity', .25)]),
              ('Снайпер-гранатомётчик', A + 'scope_elcan_4x', 'Точные выстрелы на большие дистанции. Взрыв меньше.',
               [('velocity', .30), ('spread', .30), ('explosion_radius', -.15)]),
              ('Прямое попадание', G + 'm320', 'Снаряд сам по себе калечит цель. Взрыв меньше.',
               [('damage', .30), ('headshot', .20), ('explosion_radius', -.20)])),
             (('Бережливость', A + 'sniper_extended_mag_2', 'Лишний выстрел в запасе.', [('ammo_save', .10)]),
              ('Налегке', A + 'oem_stock_tactical', 'Труба почти не сковывает движений.', [('weight', .30)]),
              ('Запасливый', A + 'extended_mag_3', 'Боезапас кончается позже, чем кажется. Взрывы чуть слабее.',
               [('ammo_save', .20), ('explosion_damage', -.10)]),
              ('Мобильная пехота', A + 'stock_ripstock', 'Стреляет на ходу и не отстаёт от отряда. Взрыв меньше.',
               [('weight', .40), ('move_spread', .40), ('explosion_radius', -.10)]))]),
}
ORDER = ['pistol', 'smg', 'shotgun', 'rifle', 'sniper', 'mg', 'rpg']
BRANCH_AXES = [-90.0, 150.0, 30.0]
EFFECT_ICON = A + 'ammo_mod_hp'
FRAMES = {'root': ('circle', 1.3), 'minor': ('diamond', 1.0), 'notable': ('diamond', 1.2), 'final': ('fate', 1.4)}


def framed(src):
    return '/ammo_mod_' in src or 'extended_mag' in src or 'oem_stock' in src


def icon_id(src):
    return 'skill/' + src.split('/')[-1].replace('_slot', '') + '.png'


def tex(path):
    return NS + ':textures/' + path


# ------------------------------------------------------------------ build one tree
def nodes_of(cls):
    _, _, _, _, col, root, branches = TREES[cls]
    out = [('root', 'root', root)]
    for bi, (n1, n2, f1, f2) in enumerate(branches):
        out += [('b%d_1' % bi, 'minor', n1), ('b%d_2' % bi, 'notable', n2), ('b%d_f1' % bi, 'final', f1), ('b%d_f2' % bi, 'final', f2)]
    return out


def layout():
    pos = {'root': (0.0, 0.0)}
    for bi, ang in enumerate(BRANCH_AXES):
        a = math.radians(ang)
        ax, ay = math.cos(a), math.sin(a)
        px, py = -ay, ax
        pos['b%d_1' % bi] = (ax * 50, ay * 50)
        pos['b%d_2' % bi] = (ax * 95, ay * 95)
        pos['b%d_f1' % bi] = (ax * 145 - px * 34, ay * 145 - py * 34)
        pos['b%d_f2' % bi] = (ax * 145 + px * 34, ay * 145 + py * 34)
    # the screen opens centred on (0, 0) = the middle of the WINDOW, but the tree frame starts lower (tabs + header),
    # so centre the bounding box 20 units below (0, 0); then the whole tree fits at 1920x1080, GUI scale 3
    xs, ys = [p[0] for p in pos.values()], [p[1] for p in pos.values()]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return {k: (round(x - cx, 1), round(y - cy + 20, 1)) for k, (x, y) in pos.items()}


def definitions(cls):
    col = TREES[cls][4]
    out = {}
    for nid, kind, (name, icon, intro, rewards) in nodes_of(cls):
        frame, size = FRAMES[kind]
        glyph = G_FATE if kind == 'final' else (G_SPEC if kind == 'notable' else G_DMG)
        title = ('%s%s %s%s' % (col, glyph, col, name)) if kind == 'final' else ('§f%s %s%s' % (glyph, col, name))
        good = [stat_line(s, v) for s, v in rewards if v > 0]
        bad = [stat_line(s, v) for s, v in rewards if v < 0]
        d = {
            'title': title,
            'description': '§7' + intro + '\n \n' + '\n'.join(good + bad),
            'frame': {'type': 'texture', 'data': {
                'unlocked': 'prominent_talents:textures/frames/%s_selected.png' % frame,
                'available': 'prominent_talents:textures/frames/%s.png' % frame}},
            'icon': {'type': 'texture', 'data': {'texture': tex(icon_id(icon))}},
            'rewards': [{'type': 'puffish_skills:attribute',
                         'data': {'attribute': '%s:%s_%s' % (NS, cls, s), 'value': v, 'operation': 'addition'}}
                        for s, v in rewards],
        }
        if size != 1.0:
            d['size'] = size
        out[nid] = d
    return out


def connections():
    uni, excl = [], []
    for bi in range(3):
        b = 'b%d_' % bi
        uni += [['root', b + '1'], [b + '1', b + '2'], [b + '2', b + 'f1'], [b + '2', b + 'f2']]
        excl.append([b + 'f1', b + 'f2'])
    return {'normal': {'unidirectional': uni}, 'exclusive': {'bidirectional': excl}}


def category(cls):
    title, tab_icon = TREES[cls][0], TREES[cls][1]
    return {
        'unlocked_by_default': True,
        'exclusive_root': False,
        'spent_points_limit': POINTS,
        'title': title,
        'icon': {'type': 'texture', 'data': {'texture': tex(icon_id(tab_icon))}},
        'background': {'texture': tex('gui/bg_%s.png' % cls), 'width': 2560, 'height': 720, 'position': 'fill_height'},
        'colors': {'connections': {
            'locked': {'fill': '#23211d', 'stroke': '#272521'},
            'available': {'fill': '#595856', 'stroke': '#605e5c'},
            'unlocked': {'fill': '#b37d12', 'stroke': '#bf8c26'},
            'excluded': {'fill': '#b31212', 'stroke': '#bf2626'}}},
    }


def experience(cls):
    return {
        'enabled': True,
        'level_limit': POINTS,
        'experience_per_level': {'type': 'expression', 'data': {'expression': XP_CURVE}},
        'sources': [{
            'type': 'puffish_skills:kill_entity',
            'data': {
                'variables': {
                    'dropped_xp': {'operations': [{'type': 'get_dropped_experience'}]},
                    'max_health': {'operations': [{'type': 'get_killed_living_entity'}, {'type': 'get_max_health'}]},
                    'is_armor_stand': {'operations': [{'type': 'get_killed_living_entity'}, {'type': 'get_type'},
                                                      {'type': 'puffish_skills:test', 'data': {'entity_type': 'minecraft:armor_stand'}}]},
                    'is_class': {'operations': [{'type': 'get_weapon_item_stack'}, {'type': '%s:gun_%s' % (NS, cls)}]},
                },
                'experience': [{'condition': 'is_class', 'expression': '(1 - is_armor_stand) * (dropped_xp / 9 + max_health / 3)'}],
                'anti_farming': {'enabled': True, 'limit_per_chunk': 25, 'reset_after_seconds': 43200},
            },
        }],
    }


# ------------------------------------------------------------------ checks
def check():
    java = open(os.path.join(HERE, 'src', 'prominence', 'taczscaling', 'GunAttrs.java'), encoding='utf-8').read()
    for s in STATS:
        if '"%s"' % s not in java:
            sys.exit('stat %s missing in GunAttrs.Stat' % s)
    for cls in ORDER:
        if '"%s"' % cls not in java:
            sys.exit('class %s missing in GunAttrs.CLASSES' % cls)
        for nid, kind, (name, icon, intro, rewards) in nodes_of(cls):
            for s, v in rewards:
                if s not in STATS:
                    sys.exit('%s/%s: unknown stat %s' % (cls, nid, s))
    pos = layout()
    pts = list(pos.items())
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if math.hypot(pts[i][1][0] - pts[j][1][0], pts[i][1][1] - pts[j][1][1]) < 34:
                sys.exit('nodes too close: %s %s' % (pts[i][0], pts[j][0]))


def write_json(path, data):
    data = icon_glyphs.restore_tree(data)  # the stat icons must stay the font's compatibility characters
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


# ------------------------------------------------------------------ art
PRE = 'assets/tacz/custom/tacz_default_gun/assets/tacz/textures/'


def tacz_zip():
    import glob
    return zipfile.ZipFile(sorted(glob.glob(os.path.join(MC, 'mods', 'TACZ-Refabricated-*.jar')))[-1])


def load_icon(z, src):
    w, h, rows = pngio.read(z.read(PRE + src + '.png'))
    if framed(src):  # card-style attachment icons: drop the border and the coloured card, keep the light symbol
        x0, y0, x1, y1 = pngio.bbox(w, h, rows)
        inset = max(3, round(0.09 * max(x1 - x0, y1 - y0)))
        for y in range(h):
            r = rows[y]
            for x in range(w):
                c = r[x * 4:x * 4 + 3]
                if (x < x0 + inset or x >= x1 - inset or y < y0 + inset or y >= y1 - inset
                        or max(c) < 150 or max(c) - min(c) > 70):
                    r[x * 4 + 3] = 0
    elif src.startswith('ammo/slot/'):  # drop the calibre banner under the cartridges (first wide opaque row, lower half)
        cut = h
        for y in range(h // 2, h):
            if sum(1 for x in range(w) if rows[y][x * 4 + 3] > 200) >= w * 0.85:
                cut = y
                break
        for y in range(cut, h):
            rows[y] = bytearray(w * 4)
    return pngio.crop_square(w, h, rows, margin=0)


def fit(w, h, rows, size):
    """integer nearest upscale (crisp pixels) or area downscale, then centre on a size x size canvas"""
    if w > size:
        return pngio.resize_box(w, h, rows, size, size)
    k = max(1, size // w)
    w, h, rows = pngio.resize_nearest(w, h, rows, w * k, h * k)
    out = pngio.blank(size, size)
    ox, oy = (size - w) // 2, (size - h) // 2
    for y in range(h):
        out[oy + y][ox * 4:(ox + w) * 4] = rows[y]
    return size, size, out


def all_icons():
    srcs = set()
    for cls in ORDER:
        srcs.add(TREES[cls][1])
        for _, _, n in nodes_of(cls):
            srcs.add(n[1])
    return srcs


# TaCZ assets are CC BY-NC-ND 4.0: the cut icons are NOT shipped in the jar. The addon core makes them on the player's
# machine (scripts/addon-tool Art.java, same rules; list in pack/prominence-addon/art.json). This writes a local preview.
PREVIEW = os.path.join(HERE, '..', '..', 'build', 'art_preview', 'assets', 'prominence')


def make_icons(z):
    names = set(z.namelist())
    missing = sorted(s for s in all_icons() | {EFFECT_ICON} if PRE + s + '.png' not in names)
    if missing:
        sys.exit('icons missing in TACZ default pack: %s' % missing)
    d = os.path.join(PREVIEW, 'textures', 'skill')
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for src in sorted(all_icons()):
        w, h, rows = fit(*load_icon(z, src), 64)
        pngio.write(os.path.join(PREVIEW, 'textures', icon_id(src)), w, h, rows)
    w, h, rows = load_icon(z, EFFECT_ICON)
    w, h, rows = pngio.resize_box(w, h, rows, 16, 16)
    canvas = pngio.blank(18, 18)
    for y in range(16):
        canvas[y + 1][4:68] = rows[y]
    os.makedirs(os.path.join(PREVIEW, 'textures', 'mob_effect'), exist_ok=True)
    pngio.write(os.path.join(PREVIEW, 'textures', 'mob_effect', 'gun_frenzy.png'), 18, 18, canvas)
    return len(all_icons())


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def make_background(z, cls, sprite, core, seed):
    W, H = 2560, 720
    w2, h2 = W // 2, H // 2
    rnd = random.Random(seed)
    gx, gy = 40, 12
    grid = [[rnd.uniform(-1, 1) for _ in range(gx + 2)] for _ in range(gy + 2)]

    def noise(u, v):
        x0, y0 = int(u), int(v)
        fx, fy = smooth(u - x0), smooth(v - y0)
        a = grid[y0][x0] + (grid[y0][x0 + 1] - grid[y0][x0]) * fx
        b = grid[y0 + 1][x0] + (grid[y0 + 1][x0 + 1] - grid[y0 + 1][x0]) * fx
        return a + (b - a) * fy
    edge = (10, 9, 11)
    mid = tuple(int(edge[i] + (core[i] - edge[i]) * 0.35) for i in range(3))
    half = []
    for y in range(h2):
        line = bytearray(w2 * 4)
        for x in range(w2):
            dx = (x - w2 * 0.5) / (w2 * 0.30)
            dy = (y - h2 * 0.46) / (h2 * 0.80)
            d = math.sqrt(dx * dx + dy * dy)
            t1 = smooth(1.0 - d / 1.6)
            t2 = smooth(1.0 - d / 0.75) ** 1.5
            n = noise(x / w2 * gx, y / h2 * gy) * 0.5 + noise(x / w2 * gx * 3 % gx, y / h2 * gy * 3 % gy) * 0.25
            side = 1.0 - 0.92 * smooth((abs(x / w2 - 0.5) - 0.20) / 0.30)
            low = 1.0 - 0.30 * smooth((y / h2 - 0.65) / 0.35)
            for c in range(3):
                v = edge[c] + (mid[c] - edge[c]) * t1 + (core[c] - mid[c]) * t2
                v = (v + n * 10 * (0.4 + t1)) * side * low
                line[x * 4 + c] = max(0, min(255, int(v)))
            line[x * 4 + 3] = 255
        half.append(line)
    _, _, rows = pngio.resize_nearest(w2, h2, half, W, H)

    def blend(x, y, r, g, b, a):
        if 0 <= x < W and 0 <= y < H and a > 0:
            p = rows[y]
            i = x * 4
            p[i] = (r * a + p[i] * (255 - a)) // 255
            p[i + 1] = (g * a + p[i + 1] * (255 - a)) // 255
            p[i + 2] = (b * a + p[i + 2] * (255 - a)) // 255
    sw, sh, spr = load_icon(z, sprite)
    x0, y0, x1, y1 = pngio.bbox(sw, sh, spr)
    k = max(1, int(min(W * 0.40 / max(1, x1 - x0), H * 0.50 / max(1, y1 - y0))))  # short guns (pistols) stay modest
    ox = W // 2 - (x0 + x1) * k // 2
    oy = int(H * 0.47) - (y0 + y1) * k // 2
    for sy in range(y0, y1):
        src = spr[sy]
        for sx in range(x0, x1):
            a = src[sx * 4 + 3]
            if not a:
                continue
            r, g, b = src[sx * 4], src[sx * 4 + 1], src[sx * 4 + 2]
            r, g, b = int(r * 0.50 + 14), int(g * 0.42 + 8), int(b * 0.36 + 4)
            al = a * 215 // 255
            for yy in range(sy * k, sy * k + k):
                for xx in range(sx * k, sx * k + k):
                    blend(ox + xx, oy + yy, r, g, b, al)
    ember = tuple(min(255, int(c * 2.6) + 40) for c in core)
    for _ in range(140):
        ex = int(rnd.gauss(W * 0.5, W * 0.13))
        ey = int(H * (0.15 + 0.75 * rnd.random() ** 1.6))
        s = rnd.choice((2, 2, 3, 3, 4, 6))
        al = rnd.randint(40, 150)
        for yy in range(s):
            for xx in range(s):
                blend(ex + xx, ey + yy, ember[0], ember[1], ember[2], al)
    pngio.write(os.path.join(ASSETS, 'textures', 'gui', 'bg_%s.png' % cls), W, H, rows, alpha=False)


def write_lang():
    ru, en = {}, {}
    for cls, label in CLASS_RU.items():
        for s in STATS:
            key = 'attribute.name.%s.%s_%s' % (NS, cls, s)
            ru[key] = '%s: %s' % (label, STAT_RU[s])
            en[key] = '%s: %s' % (cls.upper() if cls != 'gun' else 'Guns', s.replace('_', ' '))
    ru['effect.%s.gun_frenzy' % NS] = 'Боевой раж'
    en['effect.%s.gun_frenzy' % NS] = 'Battle Frenzy'
    # gun tooltip line from GunsClientInit (per-gun balance x ranged skill), see gun_balance.py
    ru['tooltip.%s.gun_balance' % NS] = 'Урон в сборке: ×%s (баланс ×%s, дальний урон ×%s)'
    en['tooltip.%s.gun_balance' % NS] = 'Pack damage: x%s (balance x%s, ranged damage x%s)'
    write_json(os.path.join(ASSETS, 'lang', 'ru_ru.json'), ru)
    write_json(os.path.join(ASSETS, 'lang', 'en_us.json'), en)


def main():
    check()
    pos = layout()
    for cls in ORDER:
        d = os.path.join(CAT_ROOT, 'guns_' + cls)
        write_json(os.path.join(d, 'category.json'), category(cls))
        write_json(os.path.join(d, 'definitions.json'), definitions(cls))
        write_json(os.path.join(d, 'skills.json'),
                   {nid: {'definition': nid, 'x': pos[nid][0], 'y': pos[nid][1], 'root': nid == 'root'} for nid, _, _ in nodes_of(cls)})
        write_json(os.path.join(d, 'connections.json'), connections())
        write_json(os.path.join(d, 'experience.json'), experience(cls))
    old = os.path.join(CAT_ROOT, 'firearms')  # the first single gun tree, replaced by these
    if os.path.isdir(old):
        shutil.rmtree(old)
    cfg_path = os.path.join(MC, 'config', 'puffish_skills', 'config.json')
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    cats = [c for c in cfg['categories'] if c != 'firearms' and not c.startswith('guns_')]
    i = cats.index('prom') + 1 if 'prom' in cats else len(cats)
    cfg['categories'] = cats[:i] + ['guns_' + c for c in ORDER] + cats[i:]
    write_json(cfg_path, cfg)
    write_lang()
    print('trees', len(ORDER), 'nodes per tree', len(nodes_of('pistol')), 'tabs', cfg['categories'][:9])
    if '--no-art' not in sys.argv:
        z = tacz_zip()
        print('icons', make_icons(z))
        gui = os.path.join(ASSETS, 'textures', 'gui')
        shutil.rmtree(gui, ignore_errors=True)
        os.makedirs(gui)
        for n, cls in enumerate(ORDER):
            make_background(z, cls, TREES[cls][2], TREES[cls][3], 1873 + n)
        print('backgrounds', len(ORDER))


if __name__ == '__main__':
    main()
