# Makes the CurseForge icon and banner of the prominence_ru mod. No AI images, no logos of the pack or of other projects.
#   icon.png   - pixel art drawn here (an eldritch tome with a slit-pupil eye, tentacles, «RU» ribbon)
#   banner.png - an in-game screenshot (Prominence II, F1 without HUD) with the title on top
# usage: python editions/curseforge/page/make_images.py [screenshots_dir]
#   screenshots_dir is the instance's minecraft/screenshots; without it only the icon is redrawn.
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = 'C:/Windows/Fonts/'
BANNER_SHOT = '2026-11-19_00.00.28.png'   # autumn forest by a lake, no HUD
BANNER_CROP = (0, 300, 1920, 780)          # 4:1 band -> 1600x400

N = 40  # icon pixel grid, scaled x10 -> 400x400
BG0, BG1 = (14, 9, 24), (46, 26, 66)
LEATHER, LEATHER_D = (74, 30, 60), (48, 18, 40)
GOLD, GOLD_D, GOLD_L = (214, 160, 48), (150, 100, 30), (250, 214, 110)
PAGE, PAGE_EDGE = (226, 212, 176), (190, 172, 132)
EYE, INK = (246, 206, 72), (20, 12, 24)
TENTACLE, TENTACLE_L = (60, 34, 84), (104, 70, 130)
ORANGE, ORANGE_D = (240, 150, 40), (170, 90, 20)


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


def icon():
    img = Image.new('RGB', (N, N), BG0)
    d = ImageDraw.Draw(img)
    px = lambda x, y, c: d.point((x, y), fill=c)
    for r in range(26, 0, -1):  # background glow
        t = 1 - r / 26
        d.ellipse([20 - r, 19 - r, 20 + r, 19 + r], fill=tuple(round(a + (b - a) * t * 0.9) for a, b in zip(BG0, BG1)))
    # tentacles behind the book: wavy, tapering, with light spots
    for base_x, side, phase, y0, top in ((7, -1, 0.0, 37, 6), (33, 1, 1.7, 37, 6), (5, -1, 2.9, 34, 16)):
        for y in range(y0, top, -1):
            t = (y0 - y) / (y0 - top)
            x = base_x + side * (2.2 * math.sin(t * 5.0 + phase) + 2.0 * t)
            w = 2.6 * (1 - t) + 0.6
            d.ellipse([x - w / 2, y - 0.5, x + w / 2, y + 0.5], fill=TENTACLE)
            if y % 4 == 0 and w > 1.4:
                px(round(x), y, TENTACLE_L)
    # the tome: pages, cover, spine, gold frame and corner studs
    d.rectangle([10, 8, 31, 33], fill=PAGE)
    d.line([(11, 33), (31, 33)], fill=PAGE_EDGE)
    d.rectangle([9, 6, 30, 31], fill=LEATHER)
    d.rectangle([9, 6, 11, 31], fill=LEATHER_D)
    for y in (9, 15, 22, 28):
        d.line([(9, y), (11, y)], fill=GOLD_D)
    d.rectangle([13, 8, 28, 29], outline=GOLD)
    d.rectangle([14, 9, 27, 28], outline=GOLD_D)
    for cx, cy in ((13, 8), (28, 8), (13, 29), (28, 29)):
        d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=GOLD)
        px(cx, cy, GOLD_L)
    # the eye with a slit pupil, and small rays around it
    cy = 18
    d.polygon([(15, cy), (17, cy - 3), (20, cy - 4), (23, cy - 4), (25, cy - 3), (27, cy), (25, cy + 3),
               (23, cy + 4), (20, cy + 4), (17, cy + 3)], fill=GOLD_D)
    d.polygon([(16, cy), (18, cy - 2), (21, cy - 3), (24, cy - 2), (26, cy), (24, cy + 2), (21, cy + 3), (18, cy + 2)],
              fill=EYE)
    d.line([(21, cy - 3), (21, cy + 3)], fill=INK)
    for y in (cy - 1, cy, cy + 1):
        px(22, y, INK)
    px(19, cy - 1, GOLD_L)
    for x, y in ((21, 11), (17, 12), (25, 12), (21, 25), (17, 24), (25, 24)):
        px(x, y, GOLD)
    # «RU» ribbon
    d.rectangle([22, 30, 38, 38], fill=ORANGE_D)
    d.rectangle([22, 30, 38, 37], fill=ORANGE)
    glyphs = {'R': ['1110', '1001', '1110', '1010', '1001'], 'U': ['1001', '1001', '1001', '1001', '0110']}
    for gx, ch in ((25, 'R'), (31, 'U')):
        for j, row in enumerate(glyphs[ch]):
            for i, bit in enumerate(row):
                if bit == '1':
                    px(gx + i, 31 + j, INK)
    img.resize((400, 400), Image.NEAREST).save(os.path.join(HERE, 'icon.png'))


def banner(shots):
    img = Image.open(os.path.join(shots, BANNER_SHOT)).convert('RGB').crop(BANNER_CROP)
    img = img.resize((1600, 400), Image.LANCZOS).convert('RGBA')
    shade = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(img.width):  # dark on the left under the text, fading out to the right
        sd.line([(x, 0), (x, img.height)], fill=(18, 14, 30, int(215 * max(0.0, 1 - x / 1150))))
    img = Image.alpha_composite(img, shade)
    d = ImageDraw.Draw(img)
    title = font('segoeuib.ttf', 104)  # «RU» at the end of the name: this is the translation, not the original pack
    d.text((70, 78), 'Prominence II', font=title, fill=(245, 238, 225), anchor='lt')
    d.text((70 + d.textlength('Prominence II ', font=title), 78), 'RU', font=title, fill=ORANGE, anchor='lt')
    d.text((70, 212), 'Русский перевод  ·  Russian translation', font=font('segoeui.ttf', 54), fill=ORANGE, anchor='lt')
    d.text((70, 292), 'неофициальный  ·  unofficial  ·  Fabric 1.20.1', font=font('segoeuil.ttf', 38),
           fill=(220, 212, 235), anchor='lt')
    img.convert('RGB').save(os.path.join(HERE, 'banner.png'))


if __name__ == '__main__':
    icon()
    print('icon.png written')
    if len(sys.argv) > 1:
        banner(sys.argv[1])
        print('banner.png written')
