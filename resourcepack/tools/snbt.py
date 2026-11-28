# snbt.py: lenient JSON loader (raw control chars inside strings) + minimal SNBT parser/writer for book tags
import json, re

def lenient_json_loads(s):
    out, ins, esc = [], False, False
    for ch in s:
        if ins:
            if esc: esc = False; out.append(ch); continue
            if ch == '\\': esc = True; out.append(ch); continue
            if ch == '"': ins = False; out.append(ch); continue
            if ch == '\n': out.append('\\n'); continue
            if ch == '\r': out.append('\\r'); continue
            if ch == '\t': out.append('\\t'); continue
            out.append(ch)
        else:
            if ch == '"': ins = True
            out.append(ch)
    return json.loads(''.join(out))

class SP:
    def __init__(self, s): self.s = s; self.i = 0
    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in ' \t\r\n': self.i += 1
    def peek(self): self.ws(); return self.s[self.i] if self.i < len(self.s) else ''
    def value(self):
        c = self.peek()
        if c == '{': return self.compound()
        if c == '[': return self.list()
        if c in '"\'': return ('str', self.quoted())
        return self.bare()
    def quoted(self):
        q = self.s[self.i]; self.i += 1; out = []
        while True:
            ch = self.s[self.i]; self.i += 1
            if ch == '\\': out.append(self.s[self.i]); self.i += 1
            elif ch == q: return ''.join(out)
            else: out.append(ch)
    def bare(self):
        j = self.i
        while self.i < len(self.s) and self.s[self.i] not in ',]}:': self.i += 1
        return ('bare', self.s[j:self.i].strip())
    def key(self):
        c = self.peek()
        if c in '"\'': return self.quoted()
        j = self.i
        while self.s[self.i] not in ':': self.i += 1
        return self.s[j:self.i].strip()
    def compound(self):
        self.i += 1; out = []
        while True:
            if self.peek() == '}': self.i += 1; return ('compound', out)
            k = self.key(); self.ws(); assert self.s[self.i] == ':'; self.i += 1
            out.append((k, self.value()))
            if self.peek() == ',': self.i += 1
    def list(self):
        self.i += 1; out = []
        # typed arrays [I; ...]
        if re.match(r'[BIL];', self.s[self.i:self.i + 2]): self.i += 2
        while True:
            if self.peek() == ']': self.i += 1; return ('list', out)
            out.append(self.value())
            if self.peek() == ',': self.i += 1

def parse_snbt(s): return SP(s).value()

def q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

def dump_snbt(v):
    t, x = v
    if t == 'compound': return '{' + ','.join((k if re.fullmatch(r'[A-Za-z0-9_.+-]+', k) else q(k)) + ':' + dump_snbt(vv) for k, vv in x) + '}'
    if t == 'list': return '[' + ','.join(dump_snbt(e) for e in x) + ']'
    if t == 'str': return q(x)
    return x

def comp_text(c):
    """plain text of a JSON text component (string / list / dict)"""
    if isinstance(c, str): return c
    if isinstance(c, list): return ''.join(comp_text(e) for e in c)
    if isinstance(c, dict):
        t = c.get('text', '') if isinstance(c.get('text', ''), str) else ''
        if 'translate' in c: t += '{' + c['translate'] + '}'
        return t + ''.join(comp_text(e) for e in c.get('extra', []))
    return ''
