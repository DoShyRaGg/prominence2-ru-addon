import zipfile, io, json, os, re, sys
from collections import defaultdict
root=sys.argv[1]; out=sys.argv[2]
en=defaultdict(dict); ru=defaultdict(dict); src={}
def loadj(b):
    t=b.decode('utf-8-sig',errors='replace')
    try: return json.loads(t)
    except Exception:
        try: return json.loads(re.sub(r',\s*([}\]])',r'\1',re.sub(r'^\s*//.*$','',t,flags=re.M)))
        except Exception: return None
def walk(z,name,depth=0):
    for n in z.namelist():
        if n.endswith('.jar') and depth<3:
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))),name+'!'+n,depth+1)
            except Exception: pass
        m=re.match(r'assets/([^/]+)/lang/(en_us|ru_ru)\.json$',n,re.I)
        if m:
            d=loadj(z.read(n))
            if not isinstance(d,dict): continue
            d={k:v for k,v in d.items() if isinstance(v,str)}
            ns=m.group(1)
            if m.group(2).lower()=='en_us': en[ns].update(d); src.setdefault(ns,name)
            else: ru[ns].update(d)
for f in sorted(os.listdir(root+'/mods')):
    if f.endswith('.jar'):
        try: walk(zipfile.ZipFile(root+'/mods/'+f),f)
        except Exception as e: print('ERR',f,e)
# existing ru from resourcepacks
for f in sorted(os.listdir(root+'/resourcepacks')):
    p=root+'/resourcepacks/'+f
    if f.endswith('.zip') and f != 'Prominence_RU.zip':  # our own pack must not count as existing ru
        try:
            z=zipfile.ZipFile(p)
            for n in z.namelist():
                m=re.match(r'assets/([^/]+)/lang/ru_ru\.json$',n,re.I)
                if m:
                    d=loadj(z.read(n))
                    if isinstance(d,dict): ru[m.group(1)].update({k:v for k,v in d.items() if isinstance(v,str)}); print('RP-ru',f,m.group(1))
        except Exception as e: print('ERR',f,e)
tot=0;chars=0;rows=[]
missing={}
for ns,d in en.items():
    mk={k:v for k,v in d.items() if k not in ru.get(ns,{}) and v.strip() and re.search('[A-Za-z]',v)}
    if mk:
        missing[ns]=mk; c=sum(len(v) for v in mk.values()); rows.append((c,len(mk),len(d),ns,src[ns])); tot+=len(mk); chars+=c
rows.sort(reverse=True)
for r in rows[:60]: print(r)
print('namespaces missing',len(rows),'keys',tot,'chars',chars)
json.dump({'missing':missing,'ru':ru,'en':en},open(out,'w',encoding='utf-8'),ensure_ascii=False)
