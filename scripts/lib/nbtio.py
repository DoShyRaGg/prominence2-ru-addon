# nbtio.py: full NBT read/write keeping tag types. Values: (type, payload). Compound payload = list of (name, (type, payload)).
import struct, gzip, io

END, BYTE, SHORT, INT, LONG, FLOAT, DOUBLE, BYTEARR, STRING, LIST, COMPOUND, INTARR, LONGARR = range(13)

class R:
    def __init__(self, b): self.b = b; self.i = 0
    def take(self, n):
        v = self.b[self.i:self.i + n]; self.i += n; return v
    def u(self, fmt):
        v = struct.unpack_from('>' + fmt, self.b, self.i); self.i += struct.calcsize('>' + fmt); return v[0]
    def string(self):
        n = self.u('H'); return self.take(n).decode('utf-8', 'surrogatepass') if n else ''

def read_payload(r, t):
    if t == BYTE: return r.u('b')
    if t == SHORT: return r.u('h')
    if t == INT: return r.u('i')
    if t == LONG: return r.u('q')
    if t == FLOAT: return r.u('f')
    if t == DOUBLE: return r.u('d')
    if t == BYTEARR: n = r.u('i'); return r.take(n)
    if t == STRING: return mutf8_decode(r)
    if t == LIST:
        et = r.u('b'); n = r.u('i')
        return (et, [read_payload(r, et) for _ in range(n)])
    if t == COMPOUND:
        out = []
        while True:
            tt = r.u('b')
            if tt == END: return out
            name = mutf8_decode(r)
            out.append((name, (tt, read_payload(r, tt))))
    if t == INTARR: n = r.u('i'); return list(struct.unpack_from('>%di' % n, r.take(4 * n)))
    if t == LONGARR: n = r.u('i'); return list(struct.unpack_from('>%dq' % n, r.take(8 * n)))
    raise ValueError('bad tag %d' % t)

def mutf8_decode(r):
    n = r.u('H'); raw = r.take(n)
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        # Java modified UTF-8: C0 80 = NUL, surrogate pairs encoded separately
        out, i = [], 0
        while i < len(raw):
            c = raw[i]
            if c < 0x80: out.append(chr(c)); i += 1
            elif c & 0xE0 == 0xC0: out.append(chr(((c & 0x1F) << 6) | (raw[i + 1] & 0x3F))); i += 2
            else: out.append(chr(((c & 0x0F) << 12) | ((raw[i + 1] & 0x3F) << 6) | (raw[i + 2] & 0x3F))); i += 3
        return ''.join(out).encode('utf-16', 'surrogatepass').decode('utf-16')

def mutf8_encode(s):
    out = bytearray()
    for ch in s.encode('utf-16-be', 'surrogatepass').decode('utf-16-be', 'surrogatepass'):
        cp = ord(ch)
        units = [cp] if cp < 0x10000 else [0xD800 + ((cp - 0x10000) >> 10), 0xDC00 + ((cp - 0x10000) & 0x3FF)]
        for u in units:
            if u != 0 and u < 0x80: out.append(u)
            elif u < 0x800: out += bytes([0xC0 | (u >> 6), 0x80 | (u & 0x3F)])
            else: out += bytes([0xE0 | (u >> 12), 0x80 | ((u >> 6) & 0x3F), 0x80 | (u & 0x3F)])
    return bytes(out)

def write_payload(w, t, v):
    if t == BYTE: w.write(struct.pack('>b', v))
    elif t == SHORT: w.write(struct.pack('>h', v))
    elif t == INT: w.write(struct.pack('>i', v))
    elif t == LONG: w.write(struct.pack('>q', v))
    elif t == FLOAT: w.write(struct.pack('>f', v))
    elif t == DOUBLE: w.write(struct.pack('>d', v))
    elif t == BYTEARR: w.write(struct.pack('>i', len(v))); w.write(v)
    elif t == STRING:
        b = mutf8_encode(v); w.write(struct.pack('>H', len(b))); w.write(b)
    elif t == LIST:
        et, items = v
        if not items: et = et if et else END
        w.write(struct.pack('>bi', et, len(items)))
        for it in items: write_payload(w, et, it)
    elif t == COMPOUND:
        for name, (tt, vv) in v:
            w.write(struct.pack('>b', tt)); b = mutf8_encode(name); w.write(struct.pack('>H', len(b))); w.write(b)
            write_payload(w, tt, vv)
        w.write(b'\x00')
    elif t == INTARR: w.write(struct.pack('>i', len(v))); w.write(struct.pack('>%di' % len(v), *v))
    elif t == LONGARR: w.write(struct.pack('>i', len(v))); w.write(struct.pack('>%dq' % len(v), *v))
    else: raise ValueError(t)

def loads(b):
    if b[:2] == b'\x1f\x8b': b = gzip.decompress(b); gz = True
    else: gz = False
    r = R(b); t = r.u('b'); name = mutf8_decode(r)
    return name, (t, read_payload(r, t)), gz

def dumps(name, tv, gz=True):
    w = io.BytesIO(); t, v = tv
    w.write(struct.pack('>b', t)); b = mutf8_encode(name); w.write(struct.pack('>H', len(b))); w.write(b)
    write_payload(w, t, v)
    data = w.getvalue()
    return gzip.compress(data, mtime=0) if gz else data

def cget(comp, key):
    for n, tv in comp:
        if n == key: return tv
    return None

def walk_strings(tv, path=''):
    """yield (path, holder_list, index) for every STRING payload so callers can rewrite in place"""
    t, v = tv
    if t == COMPOUND:
        for i, (n, ctv) in enumerate(v):
            if ctv[0] == STRING: yield (path + '/' + n, v, i)
            else: yield from walk_strings(ctv, path + '/' + n)
    elif t == LIST:
        et, items = v
        if et == STRING:
            for i in range(len(items)): yield (path + '[%d]' % i, items, i)
        else:
            for i, it in enumerate(items): yield from walk_strings((et, it), path + '[%d]' % i)
