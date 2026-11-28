# gen_texts.py (run from anywhere): writes resources/assets/prominence_tooltips/lang/{en_us,ru_ru}.json of the
# Prominence Tooltips mod, then checks every template (the same syntax as Expr.java) at levels 1..10 / the live configs.
# Sources of the numbers: vanilla 1.20.1 code; Zenith 2.0.2 code + its Patchouli book (decompiled 2026-11-26);
# config/spell_power/enchantments.json, config/combatroll/enchantments.json, config/more_rpg_classes/enchantments.json
# (read here, so rerun after changing them); config/bettercombat/server.json5 (reworked sweeping);
# Better Trims texts use config/bettertrims-server.json live (variables = flattened keys, booleans 1/0).
# Template syntax: "\n" separates lines; "?expr?" at a line start = only if expr != 0; "{expr}" number, "{expr%}" percent.
# Variables for enchantments: L level, M max level, A 0 other item / 1 armor / 2 book.
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.environ.get('PROMINENCE_MC') or os.path.realpath(os.path.join(HERE, '..', '..'))  # reads config/bettertrims-server.json etc.
OUT = os.path.join(HERE, 'resources', 'assets', 'prominence_tooltips', 'lang')
CAP_RU, CAP_EN = 'очки защиты всех вещей складываются, предел −80%', 'protection points of all pieces add up, capped at −80%'


def cfg(rel):
    p = os.path.join(MC, 'config', rel)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def cfg5(rel):
    # json5 (MCDW, Spectrum): strip comments and trailing commas
    p = os.path.join(MC, 'config', rel)
    if not os.path.exists(p):
        return {}
    t = open(p, encoding='utf-8').read()
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
    t = re.sub(r'(?m)^\s*//.*$', '', t)
    return json.loads(re.sub(r',(\s*[}\]])', r'\1', t))


SP = cfg('spell_power/enchantments.json')
CR = cfg('combatroll/enchantments.json')
RPG = cfg('more_rpg_classes/enchantments.json')


def bonus(d, k, default):
    return (d.get(k) or {}).get('bonus_per_level', default)


UI = {
    'hint': ('Hold [%s]: what the enchantments do', 'Удерживай [%s]: что делают зачарования'),
    'header': ('Enchantments in detail:', 'Зачарования подробно:'),
    'max': ('max level %s', 'макс. уровень %s'),
    'incompatible': ('not with: %s', 'не сочетается с: %s'),
    'more': ('%s more', 'и ещё %s'),
    'dmg.all': ('+%s damage to any target', '+%s урона по любой цели'),
    'dmg.undead': ('+%s more to undead', 'ещё +%s по нежити'),
    'dmg.arthropod': ('+%s more to arthropods', 'ещё +%s по членистоногим'),
    'dmg.illager': ('+%s more to illagers', 'ещё +%s по иллагерам'),
    'dmg.aquatic': ('+%s more to water creatures', 'ещё +%s по водным существам'),
    'prot.all': ('−%s%% damage from almost everything (%s protection points)', '−%s%% урона почти от всего (очков защиты: %s)'),
    'prot.fire': ('−%s%% fire and lava damage (%s points)', '−%s%% урона от огня и лавы (очков: %s)'),
    'prot.fall': ('−%s%% fall damage (%s points)', '−%s%% урона от падения (очков: %s)'),
    'prot.explosion': ('−%s%% explosion damage (%s points)', '−%s%% урона от взрывов (очков: %s)'),
    'prot.projectile': ('−%s%% projectile damage (%s points)', '−%s%% урона от снарядов (очков: %s)'),
    'prot.magic': ('−%s%% magic damage (%s points)', '−%s%% урона от магии (очков: %s)'),
    'prot.cap': (CAP_EN.replace('%', '%%'), CAP_RU.replace('%', '%%')),
    'trim.header': ('As an armor trim (per piece, pieces add up):', 'Как отделка брони (за каждую часть, складывается):'),
    'trim.off': ('this trim effect is turned off in the pack', 'эффект этой отделки отключён в сборке'),
    'trim.none': ('looks only: no effect, kept for its colours', 'только внешний вид: эффекта нет, оставлена ради цвета'),
}

TRIM = {
    'quartz': ('+{quartz_experience_bonus%} experience from orbs (4 pieces: +{quartz_experience_bonus*4%})',
               '+{quartz_experience_bonus%} опыта из сфер (4 части: +{quartz_experience_bonus*4%})'),
    'iron': ('+{iron_mining_speed_increase} mining speed (4 pieces: +{iron_mining_speed_increase*4})',
             '+{iron_mining_speed_increase} к скорости добычи (4 части: +{iron_mining_speed_increase*4})'),
    'netherite': ('−{netherite_fire_resistance%} fire and lava damage (4 pieces: −{min(1,netherite_fire_resistance*4)%})',
                  '−{netherite_fire_resistance%} урона от огня и лавы (4 части: −{min(1,netherite_fire_resistance*4)%})'),
    'redstone': ('+{redstone_movement_speed_increase%} walking, sprinting and flying speed (4 pieces: +{redstone_movement_speed_increase*4%})',
                 '+{redstone_movement_speed_increase%} к скорости шага, бега и полёта (4 части: +{redstone_movement_speed_increase*4%})'),
    'copper': ('swim faster: +{copper_swim_speed_increase} swimming push per piece',
               'плаваешь быстрее: +{copper_swim_speed_increase} к рывку в воде за часть'),
    'gold': ('?gold_effects_piglins_ignore?piglins leave you alone (pieces needed: {gold_effects_pieces_for_piglins_ignore})',
             '?gold_effects_piglins_ignore?пиглины не нападают (нужно частей: {gold_effects_pieces_for_piglins_ignore})'),
    'emerald': ('−{emerald_villager_discount%} villager prices (4 pieces: −{min(1,emerald_villager_discount*4)%})',
                '−{emerald_villager_discount%} к ценам жителей (4 части: −{min(1,emerald_villager_discount*4)%})'),
    'diamond': ('−{diamond_damage_reduction%} damage taken (4 pieces: −{diamond_damage_reduction*4%})',
                '−{diamond_damage_reduction%} получаемого урона (4 части: −{diamond_damage_reduction*4%})'),
    'lapis': ('+{lapis_enchantability} enchantability of this piece itself: better and more enchantments at the table',
              '+{lapis_enchantability} к зачаруемости самой этой вещи: на столе выпадают чары лучше и больше'),
    'amethyst': ('each second {amethyst_potion_duration_modify_chance%} chance: good potion effects do not tick down, bad ones tick twice',
                 'раз в секунду {amethyst_potion_duration_modify_chance%} шанс: хорошие эффекты не убывают, плохие убывают вдвое быстрее'),
    'coal': ('furnaces within {coal_effects_player_detection_radius} blocks smelt faster: +{coal_effects_furnace_speed_increase} extra cycle per tick per piece (1 piece = twice as fast)',
             'печи в радиусе {coal_effects_player_detection_radius} блоков плавят быстрее: +{coal_effects_furnace_speed_increase} доп. цикл за тик за часть (1 часть — вдвое быстрее)'),
    'dragons_breath': ('share your potion effects with creatures within {dragon_breath_radius} blocks per piece',
                       'делишься эффектами зелий с существами в радиусе {dragon_breath_radius} блока за часть'),
    'chorus_fruit': ('{chorus_fruit_dodge_chance%} chance to dodge an End mob attack and teleport (4 pieces: {min(1,chorus_fruit_dodge_chance*4)%})',
                     '{chorus_fruit_dodge_chance%} шанс увернуться от атаки существа Энда с телепортом (4 части: {min(1,chorus_fruit_dodge_chance*4)%})'),
    'echo_shard': ('your vibrations carry {echo_shard_vibration_distance_reduction} blocks less (sculk sensors, the Warden; 4 pieces: {echo_shard_vibration_distance_reduction*4})',
                   'твои вибрации слышно на {echo_shard_vibration_distance_reduction} блока ближе (скалк-датчики, Хранитель; 4 части: {echo_shard_vibration_distance_reduction*4})'),
    'ender_pearl': ('{ender_pearl_effects_dodge_chance%} chance to dodge any damage by teleporting (4 pieces: {min(1,ender_pearl_effects_dodge_chance*4)%})\n?ender_pearl_effects_water_damages_user?but water and rain hurt you like an enderman',
                    '{ender_pearl_effects_dodge_chance%} шанс увернуться от любого урона с телепортом (4 части: {min(1,ender_pearl_effects_dodge_chance*4)%})\n?ender_pearl_effects_water_damages_user?но вода и дождь ранят тебя, как эндермена'),
    'fire_charge': ('sets on fire: your target when you hit, your attacker when hit, for {fire_charge_fire_duration} s per piece',
                    'поджигает цель при твоём ударе и атакующего при ударе по тебе, на {fire_charge_fire_duration} с за часть'),
    'glowstone_dust': ('{glowstone_potion_amplifier_increase_chance%} chance that a good potion effect you get is one level stronger',
                       '{glowstone_potion_amplifier_increase_chance%} шанс, что хороший эффект зелья станет на уровень сильнее'),
    'leather': ('+{leather_step_height_increase} blocks step height (normally 0.6; 4 pieces: +{leather_step_height_increase*4})',
                '+{leather_step_height_increase} блока к высоте шага (обычно 0,6; 4 части: +{leather_step_height_increase*4})'),
    'nether_brick': ('?nether_brick_effects_blazes_ignore?blazes leave you alone (pieces: {nether_brick_effects_pieces_for_blazes_ignore})\n?nether_brick_effects_wither_skeletons_ignore?wither skeletons leave you alone (pieces: {nether_brick_effects_pieces_for_wither_skeletons_ignore})\n?nether_brick_effects_piglins_enrage?from {nether_brick_effects_pieces_for_piglins_enrage} pieces piglins are angry even if you wear gold',
                     '?nether_brick_effects_blazes_ignore?ифриты не нападают (частей: {nether_brick_effects_pieces_for_blazes_ignore})\n?nether_brick_effects_wither_skeletons_ignore?скелеты-иссушители не нападают (частей: {nether_brick_effects_pieces_for_wither_skeletons_ignore})\n?nether_brick_effects_piglins_enrage?с {nether_brick_effects_pieces_for_piglins_enrage} частей пиглины злятся, даже если на тебе золото'),
    'prismarine_shard': ('?prismarine_shard_effects_guardians_ignore?guardians leave you alone (pieces: {prismarine_shard_effects_pieces_for_guardians_ignore})\n?prismarine_shard_effects_mining_fatigue_immunity?from {prismarine_shard_effects_pieces_for_mining_fatigue_immunity} pieces no Mining Fatigue from elder guardians',
                         '?prismarine_shard_effects_guardians_ignore?стражи не нападают (частей: {prismarine_shard_effects_pieces_for_guardians_ignore})\n?prismarine_shard_effects_mining_fatigue_immunity?с {prismarine_shard_effects_pieces_for_mining_fatigue_immunity} частей нет Усталости от древних стражей'),
    'rabbit_hide': ('animals do not run away from you', 'животные не убегают и не пугаются тебя'),
    'slime_ball': ('−{slime_ball_effects_fall_damage_reduction%} fall damage, but +{slime_ball_effects_knockback_increase%} knockback taken (per piece)\n?slime_ball_effects_bounce?on boots: you bounce on landing and take no fall damage',
                   '−{slime_ball_effects_fall_damage_reduction%} урона от падения, но +{slime_ball_effects_knockback_increase%} к отбрасыванию по тебе (за часть)\n?slime_ball_effects_bounce?на ботинках: пружинишь при приземлении, урона от падения нет'),
    'enchanted_golden_apple': ('+{enchanted_golden_apple_effects_absorption_amount/2} absorption heart every {enchanted_golden_apple_effects_absorption_delay/20} s minus {enchanted_golden_apple_effects_absorption_delay_reduction/20} s per piece (4 pieces: every {max(0,enchanted_golden_apple_effects_absorption_delay-4*enchanted_golden_apple_effects_absorption_delay_reduction)/20} s), up to {enchanted_golden_apple_effects_max_absorption/2} hearts',
                               '+{enchanted_golden_apple_effects_absorption_amount/2} сердца поглощения раз в {enchanted_golden_apple_effects_absorption_delay/20} с минус {enchanted_golden_apple_effects_absorption_delay_reduction/20} с за каждую часть (4 части: раз в {max(0,enchanted_golden_apple_effects_absorption_delay-4*enchanted_golden_apple_effects_absorption_delay_reduction)/20} с), не больше {enchanted_golden_apple_effects_max_absorption/2} сердец'),
    'platinum': ('?platinum_effects_illagers_ignore?illagers leave you alone (pieces: {platinum_effects_pieces_for_illagers_ignore})',
                 '?platinum_effects_illagers_ignore?иллагеры не нападают (частей: {platinum_effects_pieces_for_illagers_ignore})'),
    'silver': ('at night, per piece:\n?silver_effects_movement_speed?+{silver_effects_movement_speed%} speed\n?silver_effects_jump_height?+{silver_effects_jump_height%} jump height\n?silver_effects_attack_damage?+{silver_effects_attack_damage} attack damage\n?silver_effects_attack_speed?+{silver_effects_attack_speed} attack speed\n?silver_effects_damage_reduction?−{silver_effects_damage_reduction%} damage taken\n?silver_effects_improve_vision?+{silver_effects_improve_vision%} night vision\n?silver_effects_apply_in_fixed_time==0?not in worlds without a day-night cycle',
               'ночью, за каждую часть:\n?silver_effects_movement_speed?+{silver_effects_movement_speed%} к скорости\n?silver_effects_jump_height?+{silver_effects_jump_height%} к прыжку\n?silver_effects_attack_damage?+{silver_effects_attack_damage} к урону\n?silver_effects_attack_speed?+{silver_effects_attack_speed} к скорости атаки\n?silver_effects_damage_reduction?−{silver_effects_damage_reduction%} получаемого урона\n?silver_effects_improve_vision?+{silver_effects_improve_vision%} к ночному зрению\n?silver_effects_apply_in_fixed_time==0?в мирах без смены дня и ночи не действует'),
}

E = {
    # ---- vanilla 1.20.1
    'minecraft.protection': ('−{4*L}% damage from almost everything ({L} protection points)\n' + CAP_EN,
                             '−{4*L}% урона почти от всего (очков защиты: {L})\n' + CAP_RU),
    'minecraft.fire_protection': ('−{8*L}% fire and lava damage ({2*L} points)\nyou burn {min(100,15*L)}% shorter\n' + CAP_EN,
                                  '−{8*L}% урона от огня и лавы (очков: {2*L})\nгоришь на {min(100,15*L)}% меньше\n' + CAP_RU),
    'minecraft.feather_falling': ('−{12*L}% fall damage ({3*L} points)\n' + CAP_EN, '−{12*L}% урона от падения (очков: {3*L})\n' + CAP_RU),
    'minecraft.blast_protection': ('−{8*L}% explosion damage ({2*L} points)\nexplosion knockback −{min(100,15*L)}%\n' + CAP_EN,
                                   '−{8*L}% урона от взрывов (очков: {2*L})\nотбрасывание от взрывов слабее на {min(100,15*L)}%\n' + CAP_RU),
    'minecraft.projectile_protection': ('−{8*L}% damage from arrows and other projectiles ({2*L} points)\n' + CAP_EN,
                                        '−{8*L}% урона от стрел и других снарядов (очков: {2*L})\n' + CAP_RU),
    'minecraft.respiration': ('air lasts {L+1}× longer underwater (~{15*(L+1)} s instead of 15)',
                              'воздуха под водой хватает в {L+1} раза дольше (~{15*(L+1)} с вместо 15)'),
    'minecraft.aqua_affinity': ('normal mining speed underwater (5× slower without it)', 'под водой копаешь с обычной скоростью (без зачарования в 5 раз медленнее)'),
    'minecraft.thorns': ('?L<=10?{min(100,15*L)}% chance to deal 1–4 damage to the attacker\n?L>10?the attacker always takes {L-10} damage\nwhen it triggers the piece loses 2 durability',
                         '?L<=10?{min(100,15*L)}% шанс нанести атакующему 1–4 урона\n?L>10?атакующий всегда получает {L-10} урона\nпри срабатывании вещь теряет 2 прочности'),
    'minecraft.depth_strider': ('water slows you {min(L,3)/3%} less (III = like on land)', 'в воде замедляешься на {min(L,3)/3%} меньше (III — как на суше)'),
    'minecraft.frost_walker': ('water freezes under you within {min(16,2+L)} blocks; magma blocks do not burn',
                               'вода под ногами замерзает в радиусе {min(16,2+L)} блоков; магмовые блоки не жгут'),
    'minecraft.binding_curse': ('cannot be taken off until it breaks or you die', 'нельзя снять, пока вещь не сломается или ты не умрёшь'),
    'minecraft.soul_speed': ('+{0.3*(1+0.35*L)%} speed on soul sand and soul soil (wears the boots)',
                             '+{0.3*(1+0.35*L)%} к скорости на песке и почве душ (изнашивает ботинки)'),
    'minecraft.swift_sneak': ('you sneak at {min(1,0.3+0.15*L)%} of normal speed (30% without it)',
                              'крадёшься со скоростью {min(1,0.3+0.15*L)%} от обычной (без зачарования 30%)'),
    'minecraft.sharpness': ('+{0.5*L+0.5} damage to any target', '+{0.5*L+0.5} урона по любой цели'),
    'minecraft.smite': ('+{2.5*L} damage to undead (zombies, skeletons, the Wither…)', '+{2.5*L} урона по нежити (зомби, скелеты, иссушитель…)'),
    'minecraft.bane_of_arthropods': ('+{2.5*L} damage to arthropods (spiders, silverfish, endermites, bees)\nslows them (Slowness IV) for 1–{1+0.5*L} s',
                                     '+{2.5*L} урона по членистоногим (пауки, чешуйницы, эндермиты, пчёлы)\nзамедляет их (Замедление IV) на 1–{1+0.5*L} с'),
    'minecraft.knockback': ('knocks back about {3*L} blocks further', 'отбрасывает примерно на {3*L} блока дальше'),
    'minecraft.fire_aspect': ('sets the target on fire for {4*L} s', 'поджигает цель на {4*L} с'),
    'minecraft.looting': ('up to +{L} items per regular drop\nrare drop chance +{L}% (normally 2.5%)',
                          'до +{L} предметов к каждой обычной добыче\nшанс редкой добычи +{L}% (обычно 2,5%)'),
    'minecraft.sweeping': ('Better Combat: hitting several targets weakens the swing less: at 5+ targets −{0.5*(1-0.5*min(L,M)/M)%} instead of −50%\n(the vanilla sweep attack is off in the pack)',
                           'Better Combat: удар по нескольким целям слабеет меньше: при 5+ целях −{0.5*(1-0.5*min(L,M)/M)%} вместо −50%\n(обычный взмах ванили в сборке отключён)'),
    'minecraft.efficiency': ('+{L*L+1} mining speed with the right tool', '+{L*L+1} к скорости добычи подходящим инструментом'),
    'minecraft.silk_touch': ('blocks drop themselves: ores, glass, ice, grass…', 'блоки выпадают сами собой: руда, стекло, лёд, трава…'),
    'minecraft.unbreaking': ('?A!=1?tools and weapons: {L/(L+1)%} chance not to use durability (lasts {L+1}× longer)\n?A!=0?armor: {0.4*L/(L+1)%} chance not to use durability',
                             '?A!=1?инструмент и оружие: {L/(L+1)%} шанс не потратить прочность (служит в {L+1} раза дольше)\n?A!=0?броня: {0.4*L/(L+1)%} шанс не потратить прочность'),
    'minecraft.fortune': ('ores: on average ×{1+L*(L+1)/(2*(L+2))} drops\ncrops and the like drop more as well',
                          'руда: в среднем ×{1+L*(L+1)/(2*(L+2))} добычи\nурожай, семена и т.п. тоже выпадают чаще'),
    'minecraft.power': ('+{0.25*(L+1)%} arrow damage', '+{0.25*(L+1)%} к урону стрел'),
    'minecraft.punch': ('arrows knock back about {3*L} blocks further', 'стрелы отбрасывают примерно на {3*L} блока дальше'),
    'minecraft.flame': ('arrows set the target on fire for 5 s', 'стрелы поджигают цель на 5 с'),
    'minecraft.infinity': ('normal arrows are not used up (keep at least one)', 'обычные стрелы не тратятся (нужна хотя бы одна)'),
    'minecraft.luck_of_the_sea': ('treasure: {(5+2*L)/(100-L)%} of the catch (5% without it)\njunk: {max(0,10-2*L)/(100-L)%} (10% without it)',
                                  'сокровища: {(5+2*L)/(100-L)%} улова (без зачарования 5%)\nмусор: {max(0,10-2*L)/(100-L)%} (без зачарования 10%)'),
    'minecraft.lure': ('fish bite {5*L} s sooner (normally 5–30 s)', 'клюёт на {5*L} с быстрее (обычно ждать 5–30 с)'),
    'minecraft.loyalty': ('a thrown trident flies back to you (faster with level)', 'брошенный трезубец возвращается к тебе (быстрее с уровнем)'),
    'minecraft.impaling': ('+{2.5*L} damage to water creatures (guardians, fish, dolphins…)', '+{2.5*L} урона по водным существам (стражи, рыбы, дельфины…)'),
    'minecraft.riptide': ('in water or rain the throw launches you forward (further with level); no normal throwing',
                          'в воде или под дождём бросок трезубца уносит тебя вперёд (дальше с уровнем); обычный бросок невозможен'),
    'minecraft.channeling': ('in a thunderstorm the trident calls lightning on a target under open sky', 'в грозу трезубец бьёт молнией в цель под открытым небом'),
    'minecraft.multishot': ('shoots 3 arrows for the price of one', 'выстрел тремя стрелами по цене одной'),
    'minecraft.quick_charge': ('the crossbow loads in {max(0,1.25-0.25*L)} s (1.25 s without it)', 'арбалет заряжается за {max(0,1.25-0.25*L)} с (без зачарования 1,25 с)'),
    'minecraft.piercing': ('arrows pass through up to {L+1} targets and through shields', 'стрела пробивает до {L+1} целей подряд и проходит сквозь щиты'),
    'minecraft.mending': ('experience repairs the item: 1 XP point = 2 durability', 'опыт идёт на ремонт: 1 очко опыта = 2 прочности'),
    'minecraft.vanishing_curse': ('disappears if you die with it', 'исчезает, если ты умрёшь с этой вещью'),
    # ---- Zenith 2.0.2 (Apotheosis port)
    'zenith.bane_of_illagers': ('+{2.5*L} damage to illagers (pillagers, vindicators, evokers…)', '+{2.5*L} урона по иллагерам (разбойники, поборники, заклинатели…)'),
    'zenith.berserkers_fury': ('when a creature hurts you: {2.5^L} more damage to yourself, but Resistance {L}, Strength {L} and Speed {L} for 25 s\ncooldown 45 s; not while Resistance is active',
                               'когда тебя ранит существо: ещё {2.5^L} урона по себе, но Сопротивление {L}, Сила {L} и Скорость {L} на 25 с\nперезарядка 45 с; не срабатывает, пока действует Сопротивление'),
    'zenith.capturing': ('{0.4*L}% chance that a killed creature drops its spawn egg', '{0.4*L}% шанс, что убитое существо выронит своё яйцо призыва'),
    'zenith.chainsaw': ('fells the whole tree at once (durability per log)', 'срубает всё дерево разом (прочность тратится за каждое бревно)'),
    'zenith.chromatic': ('sheared wool gets a random colour', 'состриженная шерсть получает случайный цвет'),
    'zenith.crescendo': ('+{L} extra shot(s) per load; extra shots use no arrows', '+{L} доп. выстрел(а) за одну зарядку; доп. выстрелы не тратят стрел'),
    'zenith.earths_boon': ('{L}% chance that mined stone drops a random ore', '{L}% шанс, что добытый камень даст случайную руду'),
    'zenith.endless_quiver': ('no arrow is ever used up, modded ones included', 'никакие стрелы не тратятся, в том числе из модов'),
    'zenith.exploitation': ('twice the wool (after Fortune), but the sheep takes 2 damage', 'шерсти вдвое больше (после Удачи), но овца получает 2 урона'),
    'zenith.growth_serum': ('50% chance the sheared sheep regrows its wool at once', '50% шанс, что остриженная овца сразу обрастёт шерстью'),
    'zenith.icy_thorns': ('attackers get Slowness {L+1} for {5*L}–{10*L} s', 'атакующий получает Замедление {L+1} на {5*L}–{10*L} с'),
    'zenith.infusion': ('Zenith recipe helper; does nothing on items', 'служебное зачарование рецептов Zenith; на вещах не действует'),
    'zenith.knowledge': ('all drops of mobs you kill turn into experience: {25*L} XP per item', 'вся добыча с убитых тобой мобов превращается в опыт: {25*L} опыта за каждый предмет'),
    'zenith.life_mending': ('healing you receive repairs the item: ½ heart of healing = {2^(L-1)} durability\nhealing spent on repairs does not heal you',
                            'получаемое лечение чинит вещь: ½ сердца лечения = {2^(L-1)} прочности\nлечение, ушедшее на ремонт, ты не получаешь'),
    'zenith.miners_fervor': ('any block the tool suits breaks in ~{ceil(30/min(29.9999,7.5+4.5*L))/20} s whatever its hardness (never instantly)\nnot with Efficiency',
                             'подходящий блок любой твёрдости ломается за ~{ceil(30/min(29.9999,7.5+4.5*L))/20} с (но не мгновенно)\nне сочетается с Эффективностью'),
    'zenith.natures_blessing': ('right-clicking a plant with the hoe works as bone meal and costs {max(1,6-L)} durability',
                                'ПКМ мотыгой по растению работает как костная мука и стоит {max(1,6-L)} прочности'),
    'zenith.rebounding': ('melee attackers are thrown away from you, further with level', 'атакующих в ближнем бою отбрасывает прочь, тем дальше, чем выше уровень'),
    'zenith.reflective': ('{1/max(2,7-L)%} chance to return {15*L}% of the blocked damage to the attacker (as magic)\neach trigger costs the shield 10 durability',
                          '{1/max(2,7-L)%} шанс вернуть атакующему {15*L}% заблокированного урона (магией)\nкаждое срабатывание стоит щиту 10 прочности'),
    'zenith.scavenger': ('{2.5*L}% chance a killed mob drops its loot twice (bosses too; stacks with Looting)',
                         '{2.5*L}% шанс, что убитый моб выронит добычу дважды (и боссы; складывается с Добычей)'),
    'zenith.shield_bash': ('+{3.5*L} damage when hitting with the shield\neach hit costs the shield {max(1,20-L)} durability',
                           '+{3.5*L} урона при ударе щитом\nкаждый удар стоит щиту {max(1,20-L)} прочности'),
    'zenith.spearfishing': ('{3.5*L}% chance that a creature killed by a thrown trident drops fish', '{3.5*L}% шанс, что существо, убитое брошенным трезубцем, выронит рыбу'),
    'zenith.stable_footing': ('no mining speed penalty while flying or jumping; with Aqua Affinity also while swimming',
                              'в полёте и в прыжке копаешь без штрафа к скорости; с Подводником — и при плавании'),
    'zenith.tempting': ('while you hold the hoe, farm animals follow you like food', 'пока держишь мотыгу, животные идут за тобой, как за едой'),
    # ---- Spell Power, More RPG Classes, Combat Roll (numbers from their configs)
    'spell_power.spell_power': ('+{%s*L%%} power of every magic school' % bonus(SP, 'spell_power', 0.05), '+{%s*L%%} к силе всех школ магии' % bonus(SP, 'spell_power', 0.05)),
    'spell_power.soulfrost': ('+{%s*L%%} soul and frost spell power' % bonus(SP, 'soulfrost', 0.03), '+{%s*L%%} к силе магии души и льда' % bonus(SP, 'soulfrost', 0.03)),
    'spell_power.sunfire': ('+{%s*L%%} arcane and fire spell power' % bonus(SP, 'sunfire', 0.03), '+{%s*L%%} к силе тайной магии и магии огня' % bonus(SP, 'sunfire', 0.03)),
    'spell_power.energize': ('+{%s*L%%} healing and lightning spell power' % bonus(SP, 'energize', 0.03), '+{%s*L%%} к силе лечения и магии молний' % bonus(SP, 'energize', 0.03)),
    'spell_power.critical_chance': ('+{%s*L%%} spell critical chance' % bonus(SP, 'critical_chance', 0.02), '+{%s*L%%} к шансу критического удара заклинанием' % bonus(SP, 'critical_chance', 0.02)),
    'spell_power.critical_damage': ('+{%s*L%%} spell critical damage' % bonus(SP, 'critical_damage', 0.05), '+{%s*L%%} к урону критических ударов заклинаниями' % bonus(SP, 'critical_damage', 0.05)),
    'spell_power.haste': ('+{%s*L%%} casting speed' % bonus(SP, 'haste', 0.04), '+{%s*L%%} к скорости произнесения заклинаний' % bonus(SP, 'haste', 0.04)),
    'more_rpg_classes.elemental': ('+{%s*L%%} elemental (air, earth, water) spell power' % bonus(RPG, 'elemental_mastery', 0.03), '+{%s*L%%} к силе магии стихий (воздух, земля, вода)' % bonus(RPG, 'elemental_mastery', 0.03)),
    'combatroll.longfooted': ('+{%s*L} roll distance' % bonus(CR, 'longfooted', 1.0), '+{%s*L} к дальности кувырка' % bonus(CR, 'longfooted', 1.0)),
    'combatroll.acrobat': ('−{%s*L%%} roll cooldown' % bonus(CR, 'acrobat', 0.1), '−{%s*L%%} к перезарядке кувырка' % bonus(CR, 'acrobat', 0.1)),
    'combatroll.multi_roll': ('+{%s*L} roll(s) in a row' % bonus(CR, 'multi_roll', 1.0), '+{%s*L} кувырок(а) подряд' % bonus(CR, 'multi_roll', 1.0)),
}


# ---- MCDW 9.0.4 / MCDA 5.0.2 / Spectrum 1.8.15 / Soulsweapons (decompiled 2026-11-26). Chance rolls: MCDW
# percentToOccur(n) = nextInt(100) < n. Numbers from config/mcdw/mcdw_enchantments_config.json5 (procChance, offset;
# directDamageEnchantmentMultiplier scales the damage bonuses), config/Spectrum.json5, config/soulsweapons/soulsweapons.json.
# Only enchantments enabled in those configs get texts; the rest keep their mod description.
MW = cfg5('mcdw/mcdw_enchantments_config.json5')
SPC = cfg5('Spectrum.json5')
SW = cfg('soulsweapons/soulsweapons.json')
D = MW.get('directDamageEnchantmentMultiplier', 1.0)


# prominence_trims (2026-11-26): effects of the decorative trim materials; numbers from config/prominence_trims.json "effects"
# (defaults parsed from trims/src/prominence/trims/TrimConfig.java when the file does not exist yet). Key: ns.path of the item.
PTRIM = {
    'minecraft.glowstone_dust': ('+{glowstone_dust_healing_received%} healing received (4 pieces: +{glowstone_dust_healing_received*4%})',
                                 '+{glowstone_dust_healing_received%} к получаемому лечению (4 части: +{glowstone_dust_healing_received*4%})'),
    'minecraft.glow_ink_sac': ('?glow_ink_sac_underwater_vision_pieces?night vision while under water (pieces needed: {glow_ink_sac_underwater_vision_pieces})',
                               '?glow_ink_sac_underwater_vision_pieces?ночное зрение под водой (нужно частей: {glow_ink_sac_underwater_vision_pieces})'),
    'minecraft.blaze_powder': ('+{blaze_powder_fire_spell_power%} fire spell power and +{blaze_powder_fire_damage} fire damage per hit (4 pieces: +{blaze_powder_fire_spell_power*4%} and +{blaze_powder_fire_damage*4})',
                               '+{blaze_powder_fire_spell_power%} к силе огня и +{blaze_powder_fire_damage} урона огнём при ударе (4 части: +{blaze_powder_fire_spell_power*4%} и +{blaze_powder_fire_damage*4})'),
    'spectrum.citrine_shard': ('+{citrine_shard_luck} luck: better loot in chests and fishing (4 pieces: +{citrine_shard_luck*4})',
                               '+{citrine_shard_luck} к удаче: лучше добыча в сундуках и на рыбалке (4 части: +{citrine_shard_luck*4})'),
    'spectrum.topaz_shard': ('+{topaz_shard_mining_speed%} mining speed (4 pieces: +{topaz_shard_mining_speed*4%})',
                             '+{topaz_shard_mining_speed%} к скорости добычи (4 части: +{topaz_shard_mining_speed*4%})'),
    'botania.manasteel_ingot': ('+{manasteel_ingot_spell_haste%} spell haste (4 pieces: +{manasteel_ingot_spell_haste*4%})',
                                '+{manasteel_ingot_spell_haste%} к спешке заклинаний (4 части: +{manasteel_ingot_spell_haste*4%})'),
    'minecraft.shulker_shell': ('+{shulker_shell_armor%} armor (4 pieces: +{shulker_shell_armor*4%})',
                                '+{shulker_shell_armor%} к броне (4 части: +{shulker_shell_armor*4%})'),
    'minecraft.heart_of_the_sea': ('+{heart_of_the_sea_max_health%} max health (4 pieces: +{heart_of_the_sea_max_health*4%})\n?heart_of_the_sea_conduit_pieces?conduit power in water and rain (pieces needed: {heart_of_the_sea_conduit_pieces})',
                                   '+{heart_of_the_sea_max_health%} к макс. здоровью (4 части: +{heart_of_the_sea_max_health*4%})\n?heart_of_the_sea_conduit_pieces?сила источника в воде и под дождём (нужно частей: {heart_of_the_sea_conduit_pieces})'),
    'spectrum.onyx_shard': ('+{onyx_shard_crit_damage%} critical hit damage (4 pieces: +{onyx_shard_crit_damage*4%})',
                            '+{onyx_shard_crit_damage%} к урону крита (4 части: +{onyx_shard_crit_damage*4%})'),
    'spectrum.moonstone_shard': ('+{moonstone_shard_dodge%} chance to dodge an attack (4 pieces: +{moonstone_shard_dodge*4%})',
                                 '+{moonstone_shard_dodge%} шанс уклониться от атаки (4 части: +{moonstone_shard_dodge*4%})'),
    'ae2.fluix_crystal': ('+{fluix_crystal_attack_speed%} attack speed (4 pieces: +{fluix_crystal_attack_speed*4%})',
                          '+{fluix_crystal_attack_speed%} к скорости атаки (4 части: +{fluix_crystal_attack_speed*4%})'),
    'archon.glisteel_ingot': ('+{glisteel_ingot_melee_damage%} melee damage (4 pieces: +{glisteel_ingot_melee_damage*4%})',
                              '+{glisteel_ingot_melee_damage%} к урону в ближнем бою (4 части: +{glisteel_ingot_melee_damage*4%})'),
    'botania.elementium_ingot': ('+{elementium_ingot_pixie_chance%} chance that a pixie appears when you are hit and attacks the attacker (4 pieces: +{elementium_ingot_pixie_chance*4%})',
                                 '+{elementium_ingot_pixie_chance%} шанс, что при получении урона появится пикси и нападёт на обидчика (4 части: +{elementium_ingot_pixie_chance*4%})'),
    'deeperdarker.soul_crystal': ('+{soul_crystal_life_steal%} life steal (4 pieces: +{soul_crystal_life_steal*4%})',
                                  '+{soul_crystal_life_steal%} вампиризма (4 части: +{soul_crystal_life_steal*4%})'),
    'minecraft.dragon_breath': ('+{dragon_breath_arcane_spell_power%} arcane spell power (4 pieces: +{dragon_breath_arcane_spell_power*4%})',
                                '+{dragon_breath_arcane_spell_power%} к силе тайной магии (4 части: +{dragon_breath_arcane_spell_power*4%})'),
    'botania.terrasteel_ingot': ('+{terrasteel_ingot_max_health%} max health and +{terrasteel_ingot_armor_toughness%} armor toughness (4 pieces: +{terrasteel_ingot_max_health*4%} and +{terrasteel_ingot_armor_toughness*4%})\n?terrasteel_ingot_regeneration_pieces?regeneration I (pieces needed: {terrasteel_ingot_regeneration_pieces})',
                                 '+{terrasteel_ingot_max_health%} к макс. здоровью и +{terrasteel_ingot_armor_toughness%} к стойкости брони (4 части: +{terrasteel_ingot_max_health*4%} и +{terrasteel_ingot_armor_toughness*4%})\n?terrasteel_ingot_regeneration_pieces?регенерация I (нужно частей: {terrasteel_ingot_regeneration_pieces})'),
    'minecraft.nether_star': ('+{nether_star_max_health%} max health, +{nether_star_melee_damage%} melee damage, +{nether_star_ranged_damage%} bow and crossbow damage, +{nether_star_gun_damage%} gun damage (4 pieces: four times that)\n?nether_star_wither_immunity_pieces?immune to wither (pieces needed: {nether_star_wither_immunity_pieces})',
                             '+{nether_star_max_health%} к макс. здоровью, +{nether_star_melee_damage%} к урону в ближнем бою, +{nether_star_ranged_damage%} к урону луков и арбалетов, +{nether_star_gun_damage%} к урону огнестрельного оружия (4 части: вчетверо больше)\n?nether_star_wither_immunity_pieces?иссушение не действует (нужно частей: {nether_star_wither_immunity_pieces})'),
}


def ptrim_vars():
    import re as _re
    f = os.path.join(MC, 'config', 'prominence_trims.json')
    if os.path.exists(f):
        return dict(json.load(open(f, encoding='utf-8')).get('effects', {}))
    src = open(os.path.join(HERE, '..', 'trims', 'src', 'prominence', 'trims', 'TrimConfig.java'), encoding='utf-8').read()
    return {k: float(v) for k, v in _re.findall(r'DEFAULTS\.put\("([a-z_]+)", ([0-9.]+)\);', src)}


def P(name, default):
    return ((MW.get('ENCHANTMENT_CONFIG') or {}).get(name) or {}).get('procChance') or default


def O(name, default):
    return ((MW.get('ENCHANTMENT_CONFIG') or {}).get(name) or {}).get('offset') or default


def S(key, default):
    return SPC.get(key, default)


def fmt(template_pair, **kw):
    # numbers into both texts: $name -> value
    out = []
    for t in template_pair:
        for k, v in kw.items():
            t = t.replace('$' + k, repr(round(float(v), 6)))
        out.append(t)
    return tuple(out)


E.update({
    'mcdw.ambush': fmt(('+{0.15*L*$d%} damage while you sneak and are invisible', '+{0.15*L*$d%} урона, пока ты крадёшься и невидим'), d=D),
    'mcdw.chain_reaction': fmt(('{min(100,$p*L)}% chance that extra projectiles fly out of the target the arrow hit', '{min(100,$p*L)}% шанс, что из поражённой стрелой цели разлетятся доп. снаряды'), p=P('CHAIN_REACTION', 10)),
    'mcdw.chains': fmt(('{$p}% chance to chain the target: creatures within {1.5*L} blocks are pulled to it and slowed', '{$p}% шанс сковать цель: существа в радиусе {1.5*L} блока стягиваются к ней и замедляются'), p=P('CHAINS', 20)),
    'mcdw.charge': fmt(('{$p}% chance on hit to get Speed V for {L} s', '{$p}% шанс при попадании получить Скорость V на {L} с'), p=P('CHARGE', 10)),
    'mcdw.committed': fmt(('{$p}% chance of extra damage that grows as the target loses health', '{$p}% шанс доп. урона: чем меньше здоровья осталось у цели, тем он больше'), p=P('COMMITTED', 25)),
    'mcdw.critical_hit': fmt(('{min(100,10+$p*L)}% chance of a critical hit (+50% damage) without jumping', '{min(100,10+$p*L)}% шанс нанести критический удар (+50% урона) без прыжка'), p=P('CRITICAL_HIT', 10)),
    'mcdw.dynamo': fmt(('every jump stores a charge (up to {$o}); the next hit: +{0.1*L*$d%} with 1 charge, +{0.1*L*$d*(1+0.25*($o-1))%} with {$o}',
                        'каждый прыжок копит заряд (до {$o}); следующий удар: +{0.1*L*$d%} с 1 зарядом, +{0.1*L*$d*(1+0.25*($o-1))%} с {$o}'), o=O('DYNAMO', 20), d=D),
    'mcdw.echo': fmt(('{min(100,$p+15*L)}% chance: an echo hits everything within 3 blocks of the target', '{min(100,$p+15*L)}% шанс: эхо бьёт всех в радиусе 3 блоков вокруг цели'), p=P('ECHO', 10)),
    'mcdw.enigma_resonator': fmt(('extra damage from your experience level: +{max(ln(500*L+20)/$o-1,0)*$d%} at level 500, +{max(ln(1000*L+20)/$o-1,0)*$d%} at 1000\nin this pack it only starts from level {ceil((exp($o)-20)/L)}',
                                  'доп. урон от уровня опыта: +{max(ln(500*L+20)/$o-1,0)*$d%} на 500 ур., +{max(ln(1000*L+20)/$o-1,0)*$d%} на 1000 ур.\nв сборке начинает действовать только с {ceil((exp($o)-20)/L)} ур. опыта'), o=O('ENIGMA_RESONATOR', 3.25), d=D),
    'mcdw.exploding': fmt(('{$p}% chance: the killed target explodes (radius 3), dealing {0.2*L%} of its max health around', '{$p}% шанс: убитая цель взрывается (радиус 3) и наносит окружающим {0.2*L%} своего макс. здоровья'), p=P('EXPLODING', 20)),
    'mcdw.freezing': fmt(('{min(100,$p+10*L)}% chance: Slowness and Mining Fatigue on the target for 5 s', '{min(100,$p+10*L)}% шанс: цель получает Замедление и Усталость на 5 с'), p=P('FREEZING', 30)),
    'mcdw.fuse_shot': fmt(('{min(100,$p+15*L)}% chance the arrow explodes on impact (radius 3)', '{min(100,$p+15*L)}% шанс, что стрела взорвётся при попадании (радиус 3)'), p=P('FUSE_SHOT', 20)),
    'mcdw.gravity': fmt(('{$p}% chance to pull enemies within {3*(L+1)} blocks to the target', '{$p}% шанс притянуть врагов в радиусе {3*(L+1)} блоков к цели'), p=P('GRAVITY', 30)),
    'mcdw.growing': fmt(('+{0.03*L*$d%} arrow damage per block of distance to the target (up to +{L*$d%})', '+{0.03*L*$d%} урона стрелы за каждый блок до цели (до +{L*$d%})'), d=D),
    'mcdw.guarding_strike': ('a kill gives Resistance III for {1+L} s', 'убийство даёт Сопротивление III на {1+L} с'),
    'mcdw.leeching': fmt(('a kill heals you by {(0.2+0.2*L)*$o/100%} of the victim\'s max health', 'убийство лечит тебя на {(0.2+0.2*L)*$o/100%} макс. здоровья убитого'), o=O('LEECHING', 100)),
    'mcdw.overcharge': fmt(('keep drawing: up to {L} extra charges, each +{$d%} arrow damage', 'держи тетиву дольше: до {L} доп. зарядов, каждый +{$d%} урона стрелы'), d=D),
    'mcdw.pain_cycle': fmt(('each hit costs you ½ heart and adds a stack; at 5 stacks the hit deals +{(L+1)*$d%} damage', 'каждый удар стоит тебе ½ сердца и даёт заряд; на 5-м заряде удар наносит +{(L+1)*$d%} урона'), d=D),
    'mcdw.phantoms_mark': ('the arrow makes the target glow for {5*L} s', 'стрела подсвечивает цель (Свечение) на {5*L} с'),
    'mcdw.prospector': fmt(('{min(100,$p*L)}% chance a killed mob drops an emerald', '{min(100,$p*L)}% шанс, что убитый моб выронит изумруд'), p=P('PROSPECTOR', 5)),
    'mcdw.radiance': fmt(('{$p}% chance: a Regeneration {L} cloud (radius 5) appears around you', '{$p}% шанс: вокруг тебя возникает облако Регенерации {L} (радиус 5)'), p=P('RADIANCE', 20)),
    'mcdw.radiance_shot': fmt(('{$p}% chance: a Regeneration {L} cloud appears where the arrow hits', '{$p}% шанс: там, куда попала стрела, возникает облако Регенерации {L}'), p=P('RADIANCE', 20)),
    'mcdw.rampaging': fmt(('{$p}% chance on a kill to get Haste III for {5*L} s', '{$p}% шанс при убийстве получить Спешку III на {5*L} с'), p=P('RAMPAGING', 10)),
    'mcdw.replenish': fmt(('{min(100,$p+7*L)}% chance to get the arrow back when shooting', '{min(100,$p+7*L)}% шанс вернуть стрелу при выстреле'), p=P('REPLENISH', 3)),
    'mcdw.ricochet': ('{0.03+0.07*L%} chance the arrow bounces on to another target (within 10 blocks)', '{0.03+0.07*L%} шанс, что стрела отскочит в другую цель (до 10 блоков)'),
    'mcdw.rushdown': fmt(('{$p}% chance on a kill to get Speed III for {5*L} s', '{$p}% шанс при убийстве получить Скорость III на {5*L} с'), p=P('RUSHDOWN', 10)),
    'mcdw.shared_pain': ('overkill damage goes to the nearest mob within 6 blocks', 'излишек урона при убийстве достаётся ближайшему мобу в радиусе 6 блоков'),
    'mcdw.shockwave': fmt(('{min(100,$p+15*L)}% chance: a shockwave deals 25% of the hit to everything within 3 blocks', '{min(100,$p+15*L)}% шанс: ударная волна наносит 25% урона удара всем в радиусе 3 блоков'), p=P('SHOCKWAVE', 10)),
    'mcdw.smiting': ('hitting undead: all undead within 3 blocks take {1.25*L%} of the hit (not together with Smite)', 'по нежити: вся нежить в радиусе 3 блоков получает {1.25*L%} урона удара (не вместе с Небесной карой)'),
    'mcdw.soul_devourer': fmt(('+{L/$o%} experience from kills', '+{L/$o%} опыта с убийств'), o=O('SOUL_DEVOURER', 3)),
    'mcdw.swirling': fmt(('{min(100,$p+15*L)}% chance to hit everything within 1.5 blocks for 50% damage', '{min(100,$p+15*L)}% шанс задеть всех в радиусе 1,5 блока на 50% урона'), p=P('SWIRLING', 10)),
    'mcdw.thundering': fmt(('{$p}% chance: lightning strikes enemies near the target for {5*L} damage', '{$p}% шанс: молния бьёт врагов рядом с целью на {5*L} урона'), p=P('THUNDERING', 20)),
    'mcdw.weakening': fmt(('{$p}% chance: a Weakness {L} cloud (radius 5) around the target', '{$p}% шанс: облако Слабости {L} (радиус 5) вокруг цели'), p=P('WEAKENING', 30)),
    'mcdw.wild_rage': fmt(('{min(100,$p+10*L)}% chance the target goes into a rage and attacks everyone around', '{min(100,$p+10*L)}% шанс, что цель впадёт в ярость и нападёт на всех вокруг'), p=P('WILD_RAGE', 10)),
    # MCDA (armor; MCDA adds the levels of all worn pieces where noted)
    'mcda.burning': ('{min(100,15*L)}% chance to set the attacker on fire for {3*L} s', '{min(100,15*L)}% шанс поджечь атакующего на {3*L} с'),
    'mcda.chilling': ('Slowness {2*L} and Mining Fatigue {2*L} for {L} s', 'Замедление {2*L} и Усталость {2*L} на {L} с'),
    'mcda.cowardice': ('Strength {L} while your health is full', 'Сила {L}, пока здоровье полное'),
    'mcda.frenzied': ('Haste {L} while your health is 50% or less', 'Спешка {L}, пока здоровье 50% и меньше'),
    'mcda.reckless': ('max health −60%, but permanent Strength {L}', 'макс. здоровье −60%, но постоянная Сила {L}'),
    'mcda.swiftfooted': ('a jump gives Speed {L} for 3 s', 'прыжок даёт Скорость {L} на 3 с'),
    'mcda.potion_barrier': ('drinking Instant Health gives Resistance IV for {3+L} s', 'выпив зелье исцеления, получаешь Сопротивление IV на {3+L} с'),
    'mcda.surprise_gift': ('drinking Instant Health: {min(100,50*L)}% chance to get another potion', 'выпив зелье исцеления: {min(100,50*L)}% шанс получить ещё одно зелье'),
    'mcda.fire_focus': ('+{0.25*L%} fire damage', '+{0.25*L%} к урону огнём'),
    'mcda.poison_focus': ('+{0.25*L%} poison damage', '+{0.25*L%} к урону ядом'),
    'mcda.deflect': ('{min(100,20*L)}% chance an arrow hitting you does half damage and is flung away', '{min(100,20*L)}% шанс, что стрела нанесёт тебе половину урона и отлетит'),
    'mcda.recycler': ('{min(100,10*L)}% chance to get an arrow when one hits you', '{min(100,10*L)}% шанс получить стрелу, когда в тебя попадает стрела'),
    'mcda.lucky_explorer': ('every 100 blocks travelled: {min(100,10*L)}% chance of an emerald', 'каждые 100 пройденных блоков: {min(100,10*L)}% шанс получить изумруд'),
    'mcda.bag_of_souls': ('experience is doubled only when this enchantment\'s levels on all worn armor add up to 12 (four pieces with III); less gives nothing',
                          'опыт удваивается, только если уровни этого зачарования на всей броне в сумме дают 12 (четыре части с III); меньше — бонуса нет'),
    'mcda.snowball': ('when you are attacked, a magic snowball flies at one of the attackers (up to 10 blocks) and knocks it back', 'когда тебя бьют, магический снежок летит в одного из атакующих (до 10 блоков) и отбрасывает его'),
    # Spectrum (config/Spectrum.json5)
    'spectrum.exuberance': fmt(('+{$b*L%} experience from mobs', '+{$b*L%} опыта с мобов'), b=S('ExuberanceBonusExperiencePercentPerLevel', 0.25)),
    'spectrum.improved_critical': fmt(('critical hits: +{$b*L%} damage on top of the usual +50%', 'критический удар: +{$b*L%} урона сверх обычных +50%'), b=S('ImprovedCriticalExtraDamageMultiplierPerLevel', 0.5)),
    'spectrum.first_strike': fmt(('+{$b*L} damage to targets at full health', '+{$b*L} урона по цели с полным здоровьем'), b=S('FirstStrikeDamagePerLevel', 2.0)),
    'spectrum.disarming': fmt(('{$m*L%} chance per hit to knock a mob\'s armor or held item off ({$p*L%} for players)', '{$m*L%} шанс за удар выбить у моба броню или предмет из рук (у игрока {$p*L%})'),
                              m=S('DisarmingChancePerLevelMobs', 0.01), p=S('DisarmingChancePerLevelPlayers', 0.001)),
    'spectrum.tight_grip': fmt(('+{$b*L%} attack speed', '+{$b*L%} к скорости атаки'), b=S('TightGripAttackSpeedBonusPercentPerLevel', 0.0625)),
    'spectrum.treasure_hunter': ('mob heads drop {L}× as often; players drop their head with {min(1,0.2*L)%} chance', 'головы мобов выпадают в {L} раза чаще; игрок роняет свою голову с шансом {min(1,0.2*L)%}'),
    'spectrum.sniper': ('+{L} crossbow projectile speed', '+{L} к скорости снарядов арбалета'),
    # Soulsweapons (only Chain Lightning and Tether are enabled in the pack)
    'soulsweapons.chain_lightning': fmt(('Silver Bullets chain lightning to nearby creatures: {$d*L} damage within {$r*L} blocks', 'серебряные пули бьют молнией ближайших: {$d*L} урона в радиусе {$r*L} блока'),
                                        d=SW.get('dragonbane_chain_lightning_damage_per_level', 6.0), r=SW.get('dragonbane_chain_lightning_range_per_enchant_level', 2.25)),
})


# --- checker: the Expr.java syntax in Python
def py_expr(s):
    s = s.replace('^', '**').replace('&&', ' and ').replace('||', ' or ')
    return s


FUN = {'min': min, 'max': max, 'floor': math.floor, 'ceil': math.ceil, 'round': round, 'abs': abs, 'ln': math.log, 'exp': math.exp}


def fill(t, vars):
    out = []
    for line in t.split('\n'):
        if line.startswith('?'):
            q = line.index('?', 1)
            if not eval(py_expr(line[1:q]), dict(FUN), dict(vars)):
                continue
            line = line[q + 1:]

        def rep(m):
            inner = m.group(1).strip()
            pct = inner.endswith('%')
            v = float(eval(py_expr(inner[:-1] if pct else inner), dict(FUN), dict(vars)))
            return ('%g%%' % round(v * 100, 1)) if pct else '%g' % round(v, 2)
        out.append(re.sub(r'\{([^}]*)\}', rep, line))
    return out


def flatten(d, p=''):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from flatten(v, p + k + '_')
        elif isinstance(v, bool):
            yield p + k, 1.0 if v else 0.0
        elif isinstance(v, (int, float)):
            yield p + k, float(v)


def main():
    en, ru = {}, {}
    for k, (e, r) in UI.items():
        en['prominence_tooltips.' + k], ru['prominence_tooltips.' + k] = e, r
    for k, (e, r) in TRIM.items():
        en['prominence_tooltips.trim.' + k], ru['prominence_tooltips.trim.' + k] = e, r
    for k, (e, r) in E.items():
        en['prominence_tooltips.e.' + k], ru['prominence_tooltips.e.' + k] = e, r
    for k, (e, r) in PTRIM.items():
        en['prominence_tooltips.ptrim.' + k], ru['prominence_tooltips.ptrim.' + k] = e, r
    errors = 0
    pv = ptrim_vars()
    for k, (e, r) in PTRIM.items():
        for t in (e, r):
            try:
                lines = fill(t, pv)
                if t is r and '--show' in sys.argv:
                    print('PTRIM', k, '|', ' / '.join(lines))
            except Exception as ex:
                errors += 1; print('PTRIM', k, ex)
    tv = dict(flatten(cfg('bettertrims-server.json')))
    sample = {}
    for k in TRIM:
        for lang, t in (('en', TRIM[k][0]), ('ru', TRIM[k][1])):
            try:
                lines = fill(t, tv)
                sample.setdefault(k, lines) if lang == 'ru' else None
            except Exception as ex:
                errors += 1; print('TRIM', k, lang, ex)
    for k, (e, r) in E.items():
        for t in (e, r):
            for L in range(1, 11):
                for A in (0, 1, 2):
                    try:
                        fill(t, {'L': L, 'M': 3, 'A': A})
                    except Exception as ex:
                        errors += 1; print('ENCH', k, L, A, ex); break
    os.makedirs(OUT, exist_ok=True)
    json.dump(en, open(os.path.join(OUT, 'en_us.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(ru, open(os.path.join(OUT, 'ru_ru.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('keys', len(en), '| enchantments', len(E), '| trims', len(TRIM), '+', len(PTRIM), '| errors', errors)
    if '--show' in sys.argv:
        sys.stdout.reconfigure(encoding='utf-8')
        for k, lines in sample.items():
            print(k, '|', ' / '.join(lines))
        for k in ('minecraft.unbreaking', 'zenith.miners_fervor', 'zenith.life_mending', 'minecraft.sweeping', 'minecraft.luck_of_the_sea', 'zenith.reflective'):
            print(k, 'L3', '|', ' / '.join(fill(E[k][1], {'L': 3, 'M': 3, 'A': 2})))
    return errors


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
