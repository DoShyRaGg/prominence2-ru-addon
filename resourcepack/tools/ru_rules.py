"""ru_rules.py: checks and safe automatic fixes for Russian strings, shared by lint_ru.py (the pack), mt.py (new machine
translations) and build.py (every string written into the pack), so a rebuild can't bring the same mistakes back.

Rules (see lint_ru.py for levels):
  roman  - Roman numerals typed with Cyrillic look-alikes ("ХХХ", "СХХII", "ЛIII") -> Latin
  glue   - Latin and Cyrillic glued in one word ("Edgeскорость"), a placeholder glued to a Russian word ("%sдля")
  ph     - %s / %1$s / {0} arguments and § codes must match the English string (as a set of arguments)
  modname- mod names in *.mod_integration.*.name keys stay English
  untr   - looks untranslated: no Cyrillic and two or more English words in a row
"""
import re

CODES = re.compile(r'[§&][0-9a-fk-orA-FK-OR]')
PATCHOULI = re.compile(r'\$\([^)]*\)')
CYR = 'А-Яа-яЁё'
HAS_CYR = re.compile(f'[{CYR}]')
LAT_ROMAN = 'IVXLCDM'
CYR_ROMAN = {'Х': 'X', 'С': 'C', 'М': 'M', 'Л': 'L', 'І': 'I'}  # Л is not a real look-alike, but MT writes "ЛIII" for LIII
ROMAN_TOKEN = re.compile(r'(?:(?<=[§&][0-9a-fk-orA-FK-OR])|(?<![^\W_]))([IVXLCDMХСМЛІ]{2,})(?![^\W_])')
VALID_ROMAN = re.compile(r'^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$')
LEVEL_KEY = re.compile(r'potency|level|\blvl\b|tier|rank|roman|numeral|enchantment\.level', re.I)

PH_ARG = re.compile(r'%(?:(\d+)\$)?[-#+0,(]*\d*(?:\.\d+)?([sdfxXcbeEgGoh])|\{(\d+)\}')
# a placeholder, then maybe colour codes, then a Russian letter: "%sдля", "%s§rдля" (the player sees "Xдля")
PH_GLUED = re.compile(r'(%(?:\d+\$)?[sd]|\{\d+\})((?:[§&][0-9a-fk-orA-FK-OR])*)(?=[' + CYR + '])')
DIGIT_GLUED = re.compile(r'(?<![\w.,§&])(\d+)(?=[' + CYR + ']{4,})')
GLUE_WORD = re.compile(r'[^\W\d_]*(?:[A-Za-z][' + CYR + r']|[' + CYR + r'][A-Za-z])[^\W\d_]*')
# units and short words that may follow a number or a placeholder directly
UNITS = {'м', 'км', 'см', 'мм', 'с', 'сек', 'мс', 'мин', 'ч', 'кг', 'г', 'т', 'мб', 'кб', 'гб', 'х', 'шт', 'ед', 'ур', 'ед.',
         'тик', 'тиков', 'тика', 'бл', 'блоков', 'блока', 'блок', 'й', 'го', 'я', 'е', 'ю', 'м²', 'м³', 'кдж', 'дж', 'вт', 'квт'}
WORD_AFTER = re.compile('[' + CYR + ']+')
EN_WORDS = re.compile(r"[A-Za-z][a-z']+(?:\s+[A-Za-z][a-z']+)+")


def clean(s):
    """the text a player reads: no colour codes, no Patchouli macros"""
    return PATCHOULI.sub(' ', CODES.sub('', s))


# ------------------------------------------------------------------ a) Roman numerals
def roman_issues(s, key=''):
    """[(token, latin)] for Roman numerals written with Cyrillic letters that can be fixed safely"""
    out = []
    for m in ROMAN_TOKEN.finditer(s):
        tok = m.group(1)
        if not any(c in CYR_ROMAN for c in tok):
            continue  # all Latin: fine
        has_latin = any(c in LAT_ROMAN for c in tok)
        if not has_latin and not LEVEL_KEY.search(key):
            continue  # "СС", "ХХ век" in plain text: leave it
        lat = ''.join(CYR_ROMAN.get(c, c) for c in tok)
        if VALID_ROMAN.match(lat):
            out.append((tok, lat))
    return out


def fix_roman(s, key=''):
    for tok, lat in roman_issues(s, key):
        s = re.sub(r'(?:(?<=[§&][0-9a-fk-orA-FK-OR])|(?<![^\W_]))' + re.escape(tok) + r'(?![^\W_])', lat, s)
    return s


# ------------------------------------------------------------------ b) glued words
def _unit_follows(s, end):
    w = WORD_AFTER.match(s, end)
    return w is not None and w.group(0).lower() in UNITS


def placeholder_glue(s):
    """placeholders glued to a Russian word that is not a unit: [(placeholder, word)]"""
    return [(m.group(1) + m.group(2), WORD_AFTER.match(s, m.end()).group(0)) for m in PH_GLUED.finditer(s)
            if not _unit_follows(s, m.end())]


def digit_glue(s):
    return [(m.group(1), WORD_AFTER.match(s, m.end()).group(0)) for m in DIGIT_GLUED.finditer(s) if not _unit_follows(s, m.end())]


def word_glue(s):
    """Latin and Cyrillic in one word (report only: "Edgeскорость", "ЛучшеX")"""
    t = PH_ARG.sub(' ', clean(s))
    return [w for w in (m.group(0) for m in GLUE_WORD.finditer(t)) if not re.fullmatch('[IVXLCDMХСМЛІ]+', w)]


def fix_glue(s):
    """only the unambiguous case: a space after a placeholder glued to a Russian word (not a unit). A number glued to
    a word is only reported: it can be a hex colour typed with Cyrillic letters ("00АААА") or part of a link."""
    return PH_GLUED.sub(lambda m: m.group(0) if _unit_follows(s, m.end()) else m.group(0) + ' ', s)


# ------------------------------------------------------------------ c) placeholders
def args(s):
    """the arguments a format string takes: {(index, type)}; '%%' and a bare '%' are not arguments"""
    out, n = set(), 0
    for m in PH_ARG.finditer(s.replace('%%', '')):
        if m.group(3) is not None:
            out.add(('{}', int(m.group(3))))
        elif m.group(1):
            out.add((int(m.group(1)), m.group(2).lower()))
        else:
            n += 1
            out.add((n, m.group(2).lower()))
    return out


def codes(s):
    return set(re.findall(r'§[0-9a-fk-orA-FK-OR]', s))


def placeholder_mismatch(ru, en):
    """'' when the arguments and § codes agree, otherwise a short description"""
    a, b = args(en), args(ru)
    if a != b:
        return f'arguments {sorted(map(str, a))} vs ru {sorted(map(str, b))}'
    if codes(en) != codes(ru):
        return f'§ codes {sorted(codes(en))} vs ru {sorted(codes(ru))}'
    return ''


# ------------------------------------------------------------------ e) untranslated
def looks_untranslated(s):
    t = clean(s)
    if HAS_CYR.search(t) or t.startswith('/') or '://' in t or re.fullmatch(r'[\w.:-]+', t.strip()):
        return False
    return EN_WORDS.search(t) is not None


HEX_CYR = str.maketrans('АВСЕаес', 'ABCEaec')  # Cyrillic look-alikes of hex digits
HEX_COLOR = re.compile(r'#[0-9A-Fa-fАВСЕаес]{6}(?![^\W_])')


def fix_hex(s):
    """MT writes a colour "#00AAAA" with Cyrillic А: the game cannot parse it"""
    return HEX_COLOR.sub(lambda m: m.group(0).translate(HEX_CYR), s)


def autofix(s, key=''):
    """the safe fixes, in the order lint_ru.py --fix applies them"""
    return fix_glue(fix_roman(fix_hex(s), key)) if isinstance(s, str) else s
