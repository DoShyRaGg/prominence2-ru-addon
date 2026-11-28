# Pictures for quest descriptions ({image:prominence_quests:textures/quests/<name>.png ...}), packed into
# NOTE (public addon): the picture is made from Minecraft and Alloy Forgery textures, so it is not shipped; the addon core
# builds the same picture on the player machine (scripts/addon-tool Art.java). This script is kept for reference/preview.
# Prominence_RU.zip by build.py from quest_images/. Textures come from the game jar and the mod jars.
# usage (from minecraft/): python -X utf8 ru_translation_tools/quest_images.py, then build.py.
import glob, io, os, zipfile
from PIL import Image

OUT = 'ru_translation_tools/quest_images/assets/prominence_quests/textures/quests'
MC = sorted(glob.glob('.fabric/remappedJars/minecraft-1.20.1-*/client-intermediary.jar'))[-1]
AF = glob.glob('mods/alloy-forgery-*.jar')[0]


def tex(jar, path):
    with zipfile.ZipFile(jar) as z:
        im = Image.open(io.BytesIO(z.read(path))).convert('RGBA')
    return im.crop((0, 0, im.width, im.width))  # first frame of an animated strip


def shade(im, k):
    r, g, b, a = im.split()
    return Image.merge('RGBA', [c.point(lambda v: int(v * k)) for c in (r, g, b)] + [a])


def iso(blocks, edge=48, margin=12):
    """blocks: (x, y, z, {'top','front','side'} textures); viewed from +x +z, +y up; y may be fractional (exploded)"""
    P = lambda x, y, z: ((x - z) * 0.866 * edge, (x + z) * 0.5 * edge - y * edge)
    pts = [P(x + dx, y + dy, z + dz) for x, y, z, _ in blocks for dx in (0, 1) for dy in (0, 1) for dz in (0, 1)]
    minx, miny = min(p[0] for p in pts), min(p[1] for p in pts)
    w, h = int(max(p[0] for p in pts) - minx) + 2 * margin, int(max(p[1] for p in pts) - miny) + 2 * margin
    S = lambda x, y, z: (P(x, y, z)[0] - minx + margin, P(x, y, z)[1] - miny + margin)
    canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))

    def face(img, o, u, v):
        # output p = o + s*U + t*V (s, t in [0, 1]) -> texture (s * size, t * size); PIL wants the inverse map
        U, V = (u[0] - o[0], u[1] - o[1]), (v[0] - o[0], v[1] - o[1])
        det = U[0] * V[1] - U[1] * V[0]
        n = img.width
        a, b = V[1] / det * n, -V[0] / det * n
        d, e = -U[1] / det * n, U[0] / det * n
        c, f = -(a * o[0] + b * o[1]), -(d * o[0] + e * o[1])
        layer = img.transform((w, h), Image.AFFINE, (a, b, c, d, e, f), resample=Image.NEAREST)
        canvas.alpha_composite(layer)

    for x, y, z, t in sorted(blocks, key=lambda b: (b[1], b[0] + b[2])):
        face(shade(t['top'], 1.0), S(x, y + 1, z), S(x + 1, y + 1, z), S(x, y + 1, z + 1))
        face(shade(t['front'], 0.8), S(x, y + 1, z + 1), S(x + 1, y + 1, z + 1), S(x, y, z + 1))
        face(shade(t['side'], 0.62), S(x + 1, y + 1, z + 1), S(x + 1, y + 1, z), S(x + 1, y, z + 1))
    return canvas


def alloy_forge():
    brick = tex(MC, 'assets/minecraft/textures/block/stone_bricks.png')
    cdir = 'assets/alloy_forgery/textures/block/stone_bricks_forge_controller_'
    ctrl = {'top': tex(AF, cdir + 'top.png'), 'front': tex(AF, cdir + 'front.png'), 'side': tex(AF, cdir + 'side.png')}
    B = {'top': brick, 'front': brick, 'side': brick}
    floor = [(x, z) for x in (-1, 0, 1) for z in (-1, 0, 1)]
    cross = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    blocks = [(x, 0, z, B) for x, z in floor]
    blocks += [(x, y, z, ctrl if (y, x, z) == (1, 0, 1) else B) for y in (1, 2) for x, z in cross]
    view = iso(blocks)
    # right: the three layers from above (top layer first), z = +1 (the controller side) at the bottom of each grid
    cell, gapy = 26, 16
    layers = [{c: brick for c in cross}, {**{c: brick for c in cross}, (0, 1): ctrl['front']},
              {c: brick for c in floor}]
    gw = 3 * cell
    col_h = 3 * gw + 2 * gapy
    w, h = view.width + 18 + gw + 12, max(view.height, col_h + 24)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    im.alpha_composite(view, (0, (h - view.height) // 2))
    x0, y0 = view.width + 18, (h - col_h) // 2
    for n, layer in enumerate(layers):
        gy = y0 + n * (gw + gapy)
        for gx in range(3):
            for gz in range(3):
                px, py = x0 + gx * cell, gy + gz * cell
                t = layer.get((gx - 1, gz - 1))
                if t is not None:
                    im.alpha_composite(t.resize((cell, cell), Image.NEAREST), (px, py))
                else:  # empty cell: a faint frame keeps the 3x3 grid readable
                    frame = Image.new('RGBA', (cell, cell), (0, 0, 0, 0))
                    for i in range(cell):
                        for j in (0, cell - 1):
                            frame.putpixel((i, j), (150, 150, 150, 140))
                            frame.putpixel((j, i), (150, 150, 150, 140))
                    im.alpha_composite(frame, (px, py))
    os.makedirs(OUT, exist_ok=True)
    im.save(OUT + '/alloy_forge.png')
    print('alloy_forge.png', im.size)


alloy_forge()
