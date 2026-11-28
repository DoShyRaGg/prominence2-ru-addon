# Rule-based Russian names for patterned building blocks ("<Material> <Shape> Slab", "Cracked X Tiles", ...).
# usage: patterns.py <names_en.json> <out cl_patterns.json>
import json, re, sys

# material: (adjective stem, noun nom, noun gen)
MAT = {
    'Andesite': ('андезитов', 'андезит', 'андезита'), 'Basalt': ('базальтов', 'базальт', 'базальта'),
    'Blackstone': ('чернокаменн', 'чернокамень', 'чернокамня'), 'Calcite': ('кальцитов', 'кальцит', 'кальцита'),
    'Dark Prismarine': ('тёмно-призмаринов', 'тёмный призмарин', 'тёмного призмарина'),
    'Diorite': ('диоритов', 'диорит', 'диорита'), 'End Stone': ('эндерняков', 'эндерняк', 'эндерняка'),
    'Granite': ('гранитов', 'гранит', 'гранита'), 'Prismarine': ('призмаринов', 'призмарин', 'призмарина'),
    'Purpur': ('пурпуров', 'пурпур', 'пурпура'), 'Tuff': ('туфов', 'туф', 'туфа'),
    'Netherrack': ('незерраков', 'незеррак', 'незеррака'), 'Quartz': ('кварцев', 'кварц', 'кварца'),
    'Red Sandstone': ('красно-песчаников', 'красный песчаник', 'красного песчаника'),
    'Sandstone': ('песчаников', 'песчаник', 'песчаника'), 'Stone': ('каменн', 'камень', 'камня'),
    'Deepslate': ('глубинносланцев', 'глубинный сланец', 'глубинного сланца'),
    'Smooth Stone': ('гладкокаменн', 'гладкий камень', 'гладкого камня'),
    'Polished Andesite': ('полированно-андезитов', 'полированный андезит', 'полированного андезита'),
    'Polished Diorite': ('полированно-диоритов', 'полированный диорит', 'полированного диорита'),
    'Polished Granite': ('полированно-гранитов', 'полированный гранит', 'полированного гранита'),
    'Mud': ('глиняно-грязев', 'грязь', 'грязи'), 'Dripstone': ('натечн', 'натёчный камень', 'натёчного камня'),
    'Obsidian': ('обсидианов', 'обсидиан', 'обсидиана'), 'Terracotta': ('терракотов', 'терракота', 'терракоты'),
    'Packed Mud': ('глинобитн', 'глинобит', 'глинобита'), 'Soul Sandstone': ('душепесчаников', 'песчаник душ', 'песчаника душ'),
}
# shape: (noun nom, noun gen, plural?)
SHAPE = {
    'Bricks': ('кирпичи', 'кирпичей', True), 'Brick': ('кирпичи', 'кирпичей', True),
    'Tiles': ('плитка', 'плитки', False), 'Tile': ('плитка', 'плитки', False),
    'Pavers': ('брусчатка', 'брусчатки', False), 'Paver': ('брусчатка', 'брусчатки', False),
    'Plates': ('пластины', 'пластин', True), 'Plate': ('пластины', 'пластин', True),
    'Shingles': ('черепица', 'черепицы', False), 'Shingle': ('черепица', 'черепицы', False),
}
PART = {'Slab': 'Плита', 'Stairs': 'Ступени', 'Wall': 'Стена'}
mats = sorted(MAT, key=len, reverse=True)

def adj(stem, form):
    # hard-stem adjective endings; "н" stems (каменн, чернокаменн...) behave the same
    return stem + {'pl': 'ые', 'gpl': 'ых', 'f': 'ая', 'gf': 'ой', 'm': 'ый'}[form]

def tr(s):
    m = re.match(r'^(Cracked |Mossy |Chiseled |Cobbled |Polished |Smooth )?(' + '|'.join(map(re.escape, mats)) +
                 r')(?: (Bricks?|Tiles?|Pavers?|Plates?|Shingles?|Pillar))?(?: (Slab|Stairs|Wall))?$', s)
    if not m:
        return None
    pre, mat, shape, part = m.groups()
    stem, noun, gen = MAT[mat]
    pre = (pre or '').strip()
    if shape == 'Pillar':
        return None if part or pre else f'{adj(stem, "f").capitalize()} колонна'
    if shape:
        nom, sgen, pl = SHAPE[shape]
        if part:
            body = f'{adj(stem, "gpl" if pl else "gf")} {sgen}'
            if pre == 'Cracked':
                body = ('треснувших ' if pl else 'треснувшей ') + body
            elif pre == 'Mossy':
                body = ('замшелых ' if pl else 'замшелой ') + body
            elif pre:
                return None
            return f'{PART[part]} из {body}'
        body = f'{adj(stem, "pl" if pl else "f")} {nom}'
        if pre == 'Cracked':
            body = ('треснувшие ' if pl else 'треснувшая ') + body
        elif pre == 'Mossy':
            body = ('замшелые ' if pl else 'замшелая ') + body
        elif pre:
            return None
        return body[:1].upper() + body[1:]
    # no shape: material itself with a prefix
    word = {'Chiseled': ('Резной', 'резного'), 'Cobbled': ('Колотый', 'колотого'), 'Polished': ('Полированный', 'полированного'),
            'Smooth': ('Гладкий', 'гладкого'), 'Cracked': ('Треснувший', 'треснувшего'), 'Mossy': ('Замшелый', 'замшелого')}
    if not pre:
        return None
    if ' ' in noun:  # compound noun: decline only the prefix, keep the phrase
        first, gen_first = word[pre]
        return f'{PART[part]} из {gen_first} {gen}' if part else f'{first} {noun}'
    first, gen_first = word[pre]
    return f'{PART[part]} из {gen_first} {gen}' if part else f'{first} {noun}'

COLOR_GEN_M = {'White': 'белого', 'Orange': 'оранжевого', 'Magenta': 'пурпурного', 'Light Blue': 'голубого', 'Yellow': 'жёлтого',
               'Lime': 'лаймового', 'Pink': 'розового', 'Gray': 'серого', 'Light Gray': 'светло-серого', 'Cyan': 'бирюзового',
               'Purple': 'фиолетового', 'Blue': 'синего', 'Brown': 'коричневого', 'Green': 'зелёного', 'Red': 'красного', 'Black': 'чёрного'}
COLOR_M = {k: (v[:-3] + ('ий' if v.endswith('его') else 'ый')) for k, v in COLOR_GEN_M.items()}
WOOD = {
    'Kapok': 'капока', 'Magnolia': 'магнолии', 'Socotra': 'сокотры', 'Brimwood': 'серного дерева', 'Cobalt': 'кобальтового дерева',
    'Silver Birch': 'серебристой берёзы', 'Small Oak': 'малого дуба', 'Maple': 'клёна', 'Pine': 'сосны', 'Larch': 'лиственницы',
    'Palm': 'пальмы', 'Willow': 'ивы', 'Redwood': 'секвойи', 'Eucalyptus': 'эвкалипта', 'Joshua': 'юкки', 'Mauve': 'лилового дерева',
    'Cypress': 'кипариса', 'Baobab': 'баобаба', 'Blackwood': 'чёрного дерева', 'Dead': 'мёртвого дерева', 'Golden Larch': 'золотой лиственницы',
    'Orange Maple': 'оранжевого клёна', 'Red Maple': 'красного клёна', 'Enchanted Birch': 'зачарованной берёзы', 'Empyreal': 'эмпирейского дерева',
    'Oak': 'дуба', 'Spruce': 'ели', 'Jungle': 'тропического дерева', 'Mangrove': 'мангра', 'Cherry': 'вишни', 'Dark Oak': 'тёмного дуба',
    'Acacia': 'акации', 'Birch': 'берёзы', 'Bamboo': 'бамбука', 'Ashen': 'пепельного дерева', 'Dead Pine': 'мёртвой сосны',
}
for c, g in COLOR_GEN_M.items():
    WOOD[c + ' Bioshroom'] = g + ' биогриба'
    WOOD[c + ' Magnolia'] = {'White': 'белой', 'Pink': 'розовой', 'Blue': 'синей'}.get(c, g) + ' магнолии'
WPART = {  # "{g}" = wood genitive
    'Button': 'Кнопка из {g}', 'Door': 'Дверь из {g}', 'Fence': 'Забор из {g}', 'Fence Gate': 'Калитка из {g}',
    'Hanging Sign': 'Подвесная табличка из {g}', 'Sign': 'Табличка из {g}', 'Planks': 'Доски из {g}',
    'Pressure Plate': 'Нажимная плита из {g}', 'Slab': 'Плита из {g}', 'Stairs': 'Ступени из {g}', 'Trapdoor': 'Люк из {g}',
    'Hyphae': 'Гифы {g}', 'Stem': 'Стебель {g}', 'Leaves': 'Листва {g}', 'Log': 'Бревно {g}', 'Sapling': 'Саженец {g}',
    'Shrub': 'Куст {g}', 'Wood': 'Древесина {g}', 'Branch': 'Ветка {g}', 'Boat': 'Лодка из {g}', 'Boat with Chest': 'Лодка из {g} с сундуком',
    'Chest Boat': 'Лодка из {g} с сундуком', 'Leaf Pile': 'Груда листьев {g}', 'Vines': 'Лианы {g}', 'Flowers': 'Цветы {g}',
    'Train Track': 'Рельсы из {g}', 'Beam': 'Балка из {g}', 'Palisade': 'Частокол из {g}', 'Seat': 'Сиденье из {g}', 'Support': 'Опора из {g}',
}
STRIP = {'Log': 'Обтёсанное бревно {g}', 'Wood': 'Обтёсанная древесина {g}', 'Hyphae': 'Обтёсанные гифы {g}', 'Stem': 'Обтёсанный стебель {g}'}
woods = sorted(WOOD, key=len, reverse=True)
wparts = sorted(WPART, key=len, reverse=True)

def tr_wood(s):
    m = re.match(r'^(Stripped |Narrow |Wide |Incomplete (?:Narrow |Wide )?)?(' + '|'.join(map(re.escape, woods)) + r') (' +
                 '|'.join(map(re.escape, wparts)) + r')$', s)
    if not m:
        m2 = re.match(r'^(' + '|'.join(map(re.escape, COLOR_M)) + r') Snowbelle$', s)
        return f'{COLOR_M[m2.group(1)].capitalize()} подснежник' if m2 else None
    pre, wood, part = m.groups()
    g = WOOD[wood]
    pre = (pre or '').strip()
    if pre == 'Stripped':
        return STRIP[part].format(g=g) if part in STRIP else None
    if pre:
        if not part.startswith('Train Track') and part != 'Track':
            return None
        lead = {'Narrow': 'Узкие ', 'Wide': 'Широкие ', 'Incomplete': 'Незавершённые ', 'Incomplete Narrow': 'Незавершённые узкие ',
                'Incomplete Wide': 'Незавершённые широкие '}[pre]
        return lead + 'рельсы из ' + g
    return WPART[part].format(g=g)

def tr_mossy(s):
    m = re.match(r'^(Mossy Cobbled|Raw) (' + '|'.join(map(re.escape, mats)) + r')(?: (Slab|Stairs|Wall))?$', s)
    if not m:
        return None
    pre, mat, part = m.groups()
    _, noun, gen = MAT[mat]
    first, gfirst = {'Mossy Cobbled': ('Замшелый колотый', 'замшелого колотого'), 'Raw': ('Необработанный', 'необработанного')}[pre]
    return f'{PART[part]} из {gfirst} {gen}' if part else f'{first} {noun}'

def tr_all(s):
    return tr(s) or tr_wood(s) or tr_mossy(s) or (tr_wood(s.replace(' Track', ' Train Track')) if s.startswith('Incomplete') else None)

src = json.load(open(sys.argv[1], encoding='utf-8'))
names = list(next(iter(src.values())).values())
out = {}
for s in names:
    t = tr_all(s)
    if t:
        out[s] = t
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('patterned', len(out), 'of', len(names))
for k in list(out)[:12]:
    print(k, '->', out[k])
