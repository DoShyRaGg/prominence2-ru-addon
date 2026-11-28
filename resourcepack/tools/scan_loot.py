# Count literal item names/lore set by loot tables, recipes and advancements (set_name / set_lore / display Name).
import zipfile, io, re, sys, glob, os, collections
mc = sys.argv[1]
TXT = re.compile(r'"text"\s*:\s*"((?:[^"\\]|\\.){3,})"')
found = collections.Counter()
samples = {}

def walk_zip(z, name, depth=0):
    for n in z.namelist():
        if n.endswith('.jar') and depth < 2:
            try:
                walk_zip(zipfile.ZipFile(io.BytesIO(z.read(n))), name + '!' + n, depth + 1)
            except Exception:
                pass
        elif n.startswith('data/') and n.endswith('.json') and '/lang/' not in n:
            t = z.read(n).decode('utf-8', 'replace')
            if 'set_name' in t or 'set_lore' in t or '"Name' in t or 'Lore' in t or '"display"' in t:
                hits = [h for h in TXT.findall(t) if re.search('[A-Za-z]{3}', h)]
                if hits:
                    k = name + ':' + '/'.join(n.split('/')[1:3])
                    found[k] += len(hits)
                    samples.setdefault(k, hits[0])

for f in glob.glob(mc + '/datapacks/*.zip') + glob.glob(mc + '/mods/*.jar'):
    try:
        walk_zip(zipfile.ZipFile(f), os.path.basename(f))
    except Exception:
        pass
for k, v in found.most_common(25):
    print(v, k, '|', samples[k][:60])
print('total', sum(found.values()))
