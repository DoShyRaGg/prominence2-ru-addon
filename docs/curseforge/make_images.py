# Draws the CurseForge icon and banner of the prominence_ru mod (no logos of the pack or of other projects).
# usage: python docs/curseforge/make_images.py  -> docs/curseforge/icon.png, banner.png
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = 'C:/Windows/Fonts/'
TOP, BOTTOM = (52, 40, 82), (18, 14, 30)
PAGE, PAGE_SHADE, INK = (236, 224, 196), (206, 190, 158), (58, 40, 26)
ACCENT = (240, 150, 40)
S = 4  # supersampling


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


def gradient(w, h):
    img = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM)))
    return img


def book(size):
    """An open book with «A» and «Я» on its pages, size x size, transparent background."""
    n = size * S
    img = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c, top, bot, w = n / 2, n * 0.22, n * 0.80, n * 0.40
    left = [(c, top + n * 0.04), (c - w, top - n * 0.02), (c - w, bot - n * 0.06), (c, bot)]
    right = [(c, top + n * 0.04), (c + w, top - n * 0.02), (c + w, bot - n * 0.06), (c, bot)]
    shadow = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon([(x + n * 0.02, y + n * 0.03) for x, y in left + right[::-1]], fill=(0, 0, 0, 140))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(n * 0.02)))
    d = ImageDraw.Draw(img)
    # page edges under the top pages
    d.polygon([(x, y + n * 0.025) for x, y in left], fill=PAGE_SHADE)
    d.polygon([(x, y + n * 0.025) for x, y in right], fill=PAGE_SHADE)
    d.polygon(left, fill=PAGE)
    d.polygon(right, fill=PAGE)
    d.line([(c, top + n * 0.04), (c, bot)], fill=INK, width=max(1, n // 120))
    f = font('cambriab.ttf', int(n * 0.30))
    for ch, cx in (('A', c - w / 2), ('Я', c + w / 2)):
        d.text((cx, (top + bot) / 2), ch, font=f, fill=INK, anchor='mm')
    # bookmark ribbon in the accent colour
    rx = c + w - n * 0.08
    d.polygon([(rx, top), (rx + n * 0.05, top), (rx + n * 0.05, bot + n * 0.06),
               (rx + n * 0.025, bot + n * 0.035), (rx, bot + n * 0.06)], fill=ACCENT)
    return img.resize((size, size), Image.LANCZOS)


def rounded(img, radius):
    mask = Image.new('L', (img.width * S, img.height * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, mask.width - 1, mask.height - 1], radius * S, fill=255)
    out = img.convert('RGBA')
    out.putalpha(mask.resize(img.size, Image.LANCZOS))
    return out


def icon():
    bg = gradient(400, 400).convert('RGBA')
    bg.alpha_composite(book(360), (20, 30))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([268, 318, 382, 382], 14, fill=ACCENT)
    d.text((325, 349), 'RU', font=font('segoeuib.ttf', 44), fill=BOTTOM, anchor='mm')
    rounded(bg, 48).save(os.path.join(HERE, 'icon.png'))


def banner():
    w, h = 1600, 400
    bg = gradient(w, h).convert('RGBA')
    bg.alpha_composite(book(340), (60, 40))
    d = ImageDraw.Draw(bg)
    x = 460
    d.text((x, 92), 'Prominence II', font=font('segoeuib.ttf', 104), fill=(245, 238, 225), anchor='lt')
    d.text((x, 222), 'Русский перевод  ·  Russian translation', font=font('segoeui.ttf', 54), fill=ACCENT, anchor='lt')
    d.text((x, 300), 'неофициальный  ·  unofficial  ·  Fabric 1.20.1', font=font('segoeuil.ttf', 38), fill=(190, 180, 210), anchor='lt')
    bg.convert('RGB').save(os.path.join(HERE, 'banner.png'))


if __name__ == '__main__':
    icon()
    banner()
    print('icon.png, banner.png written to', HERE)
