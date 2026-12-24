# icon_glyphs.py: the stat icons of Prominence II's font (Prominent, assets/minecraft/font/default.json) are CJK
# compatibility characters (U+F933..U+F977). Unicode normalisation (NFC: machine translation, some editors) turns each
# into the look-alike common character (U+F951 -> U+964B), which the font does not map, so the icon becomes a plain
# Chinese character. restore() puts the icon characters back; only the 50 characters the font maps are touched, so real
# Chinese text (quotes in lore books) stays as it is.
import unicodedata

FONT_ICONS = ('\uf933\uf934\uf935\uf937\uf938\uf939\uf940\uf941\uf942\uf943\uf944\uf945\uf946\uf947\uf948\uf949'
              '\uf950\uf951\uf952\uf953\uf954\uf955\uf956\uf957\uf958\uf959\uf960\uf961\uf962\uf963\uf964\uf965'
              '\uf966\uf967\uf968\uf969\uf96a\uf96b\uf96c\uf96d\uf96e\uf96f\uf970\uf971\uf972\uf973\uf974\uf975'
              '\uf976\uf977')
_BACK = str.maketrans({unicodedata.normalize('NFC', c): c for c in FONT_ICONS})


def restore(text):
    """the text with the font's icon characters put back (for text that is not Chinese: lang values, skill trees)"""
    return text.translate(_BACK) if isinstance(text, str) else text


def restore_tree(obj):
    """restore() over every string of a JSON value (dicts, lists), keys included"""
    if isinstance(obj, str):
        return restore(obj)
    if isinstance(obj, list):
        return [restore_tree(x) for x in obj]
    if isinstance(obj, dict):
        return {restore(k): restore_tree(v) for k, v in obj.items()}
    return obj
