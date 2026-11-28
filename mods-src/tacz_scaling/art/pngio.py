# pngio.py: minimal pure-Python PNG reader/writer (no PIL in this Python).
# read(bytes) -> (w, h, rows) where rows is a list of bytearrays of RGBA pixels; 8-bit, non-interlaced only.
# write(path, w, h, rows, alpha=True) writes 8-bit RGBA (or RGB) with filter 0.
import struct, zlib


def read(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    pos, idat, plte, trns = 8, b'', None, None
    w = h = depth = ctype = None
    while pos < len(data):
        n, = struct.unpack('>I', data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if tag == b'IHDR':
            w, h, depth, ctype, _, _, interlace = struct.unpack('>IIBBBBB', body)
            if depth != 8 or interlace:
                raise ValueError('only 8-bit non-interlaced PNG supported (depth %d, interlace %d)' % (depth, interlace))
        elif tag == b'PLTE':
            plte = body
        elif tag == b'tRNS':
            trns = body
        elif tag == b'IDAT':
            idat += body
        elif tag == b'IEND':
            break
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(idat)
    stride = w * bpp
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = line
        out = bytearray(w * 4)
        for x in range(w):
            if ctype == 6:
                out[x * 4:x * 4 + 4] = line[x * 4:x * 4 + 4]
            elif ctype == 2:
                out[x * 4:x * 4 + 4] = line[x * 3:x * 3 + 3] + b'\xff'
            elif ctype == 0:
                g = line[x]
                out[x * 4:x * 4 + 4] = bytes((g, g, g, 255))
            elif ctype == 4:
                g = line[x * 2]
                out[x * 4:x * 4 + 4] = bytes((g, g, g, line[x * 2 + 1]))
            else:  # palette
                k = line[x]
                alpha = trns[k] if trns is not None and k < len(trns) else 255
                out[x * 4:x * 4 + 4] = plte[k * 3:k * 3 + 3] + bytes((alpha,))
        rows.append(out)
    return w, h, rows


def write(path, w, h, rows, alpha=True):
    def chunk(tag, body):
        return struct.pack('>I', len(body)) + tag + body + struct.pack('>I', zlib.crc32(tag + body) & 0xffffffff)
    raw = bytearray()
    for r in rows:
        raw.append(0)
        if alpha:
            raw += r
        else:
            raw += bytes(b for i, b in enumerate(r) if i % 4 != 3)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')
        f.write(chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6 if alpha else 2, 0, 0, 0)))
        f.write(chunk(b'IDAT', zlib.compress(bytes(raw), 9)))
        f.write(chunk(b'IEND', b''))


def blank(w, h, rgba=(0, 0, 0, 0)):
    return [bytearray(bytes(rgba) * w) for _ in range(h)]


def bbox(w, h, rows, min_alpha=8):
    xs, ys = [], []
    for y in range(h):
        r = rows[y]
        for x in range(w):
            if r[x * 4 + 3] >= min_alpha:
                xs.append(x)
                ys.append(y)
    if not xs:
        return 0, 0, w, h
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def crop_square(w, h, rows, margin=1):
    """crop to visible pixels, pad to a centred square with `margin` transparent pixels"""
    x0, y0, x1, y1 = bbox(w, h, rows)
    cw, ch = x1 - x0, y1 - y0
    s = max(cw, ch) + 2 * margin
    out = blank(s, s)
    ox, oy = (s - cw) // 2, (s - ch) // 2
    for y in range(ch):
        out[oy + y][ox * 4:(ox + cw) * 4] = rows[y0 + y][x0 * 4:x1 * 4]
    return s, s, out


def resize_nearest(w, h, rows, nw, nh):
    out = []
    for y in range(nh):
        src = rows[min(h - 1, y * h // nh)]
        line = bytearray(nw * 4)
        for x in range(nw):
            sx = min(w - 1, x * w // nw)
            line[x * 4:x * 4 + 4] = src[sx * 4:sx * 4 + 4]
        out.append(line)
    return nw, nh, out


def resize_box(w, h, rows, nw, nh):
    """area-average downscale (alpha-weighted colour)"""
    out = []
    for y in range(nh):
        sy0, sy1 = y * h // nh, max(y * h // nh + 1, (y + 1) * h // nh)
        line = bytearray(nw * 4)
        for x in range(nw):
            sx0, sx1 = x * w // nw, max(x * w // nw + 1, (x + 1) * w // nw)
            r = g = b = a = n = 0
            for yy in range(sy0, sy1):
                src = rows[yy]
                for xx in range(sx0, sx1):
                    al = src[xx * 4 + 3]
                    r += src[xx * 4] * al
                    g += src[xx * 4 + 1] * al
                    b += src[xx * 4 + 2] * al
                    a += al
                    n += 1
            if a:
                line[x * 4:x * 4 + 4] = bytes((r // a, g // a, b // a, a // n))
        out.append(line)
    return nw, nh, out
