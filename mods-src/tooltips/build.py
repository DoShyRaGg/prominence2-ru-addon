# build.py: regenerate the lang texts (gen_texts.py) and compile the Prominence Tooltips client mod into
# mods/prominence-tooltips-1.0.0.jar (copy of tacz_scaling/build.py). No Gradle: javac against the intermediary
# Minecraft jar Fabric Loader caches in .fabric/remappedJars, so the sources use intermediary names (class_xxxx).
# Run from anywhere; needs JDK 17+ (JAVAC env var or the default JDK 21 path).
import json
import glob, os, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.environ.get('PROMINENCE_MC')  # minecraft/ folder of an instance with Prominence II 4.1.12 + this addon (read only)
if not MC or not os.path.isdir(os.path.join(MC, 'mods')):
    raise SystemExit('set PROMINENCE_MC to the minecraft folder of a Prominence II 4.1.12 instance with the addon installed')
LIBS = os.environ.get('PRISM_LIBRARIES') or os.path.abspath(os.path.join(MC, '..', '..', '..', 'libraries'))  # PrismLauncher/libraries
JAVAC = os.environ.get('JAVAC', 'javac')
_VER = json.load(open(os.path.join(HERE, 'resources', 'fabric.mod.json'), encoding='utf-8'))['version']
OUT = os.path.join(HERE, '..', '..', 'build', 'libs', 'prominence-tooltips-' + _VER + '.jar')
os.makedirs(os.path.dirname(OUT), exist_ok=True)


def newest(pattern):
    found = sorted(glob.glob(pattern, recursive=True))
    if not found:
        sys.exit('missing: ' + pattern)
    return found[-1]


def nested(jar, prefixes, out_dir):
    # jar-in-jar libraries (Fabric API modules) are invisible to javac until extracted
    found = []
    with zipfile.ZipFile(jar) as z:
        for n in z.namelist():
            base = n.rsplit('/', 1)[-1]
            if n.startswith('META-INF/jars/') and n.endswith('.jar') and any(base.startswith(p) for p in prefixes):
                dst = os.path.join(out_dir, base)
                with open(dst, 'wb') as f:
                    f.write(z.read(n))
                found.append(dst)
    return found


if subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_texts.py')]).returncode:
    sys.exit('gen_texts.py found broken templates')
tmp = tempfile.mkdtemp(prefix='prominence_tooltips_')
cp = [
    newest(os.path.join(MC, '.fabric', 'remappedJars', 'minecraft-1.20.1-*', 'client-intermediary.jar')),
    newest(os.path.join(LIBS, 'net', 'fabricmc', 'fabric-loader', '*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'google', 'code', 'gson', 'gson', '2.10*', '*.jar')),
    newest(os.path.join(LIBS, 'org', 'apache', 'logging', 'log4j', 'log4j-api', '*', 'log4j-api-*.jar')),
    newest(os.path.join(LIBS, 'it', 'unimi', 'dsi', 'fastutil', '*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'mojang', 'datafixerupper', '*', '*.jar')),  # Registry implements Keyable
    newest(os.path.join(LIBS, 'com', 'mojang', 'brigadier', '*', '*.jar')),  # Text extends brigadier Message
]
cp += nested(newest(os.path.join(MC, 'mods', 'fabric-api-*.jar')), ('fabric-api-base', 'fabric-item-api-v1', 'fabric-screen-api-v1'), tmp)
srcs = glob.glob(os.path.join(HERE, 'src', '**', '*.java'), recursive=True)

def _zput(z, path, arc):
    """reproducible jar entry: same bytes for the same sources (packwiz hashes the release jars)"""
    info = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    with open(path, 'rb') as f:
        z.writestr(info, f.read())


try:
    classes = os.path.join(tmp, 'classes')
    argfile = os.path.join(tmp, 'args.txt')
    with open(argfile, 'w', encoding='utf-8') as f:
        f.write('--release 17\n-proc:none\n-nowarn\n-encoding UTF-8\n-d "%s"\n-cp "%s"\n' % (classes.replace('\\', '/'), ';'.join(cp).replace('\\', '/')))
        f.writelines('"%s"\n' % s.replace('\\', '/') for s in srcs)
    r = subprocess.run([JAVAC, '@' + argfile], capture_output=True, text=True, errors='replace')
    if r.returncode:
        sys.exit('javac failed:\n' + r.stdout + r.stderr)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in sorted(os.walk(classes)):
            for fn in sorted(files):
                p = os.path.join(root, fn)
                _zput(z, p, os.path.relpath(p, classes).replace('\\', '/'))
        res = os.path.join(HERE, 'resources')  # fabric.mod.json, assets/prominence_tooltips/lang
        for root, _, files in sorted(os.walk(res)):
            for fn in sorted(files):
                p = os.path.join(root, fn)
                _zput(z, p, os.path.relpath(p, res).replace('\\', '/'))
    print('built', OUT, os.path.getsize(OUT), 'bytes')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
