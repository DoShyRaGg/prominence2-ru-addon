# build.py: the standalone Russian translation mod (prominence_ru) -> build/libs/prominence-ru-<version>.jar.
# Classes: javac like perf_fixes/build.py; packs: scripts/ru_mod_pack.py from pack/resourcepacks (build.py --pack output).
# No Gradle: javac against the intermediary Minecraft jar Fabric Loader caches in .fabric/remappedJars,
# so the sources use intermediary names (class_xxxx/method_xxxx) and the mixins use remap = false.
# Run from anywhere; needs JDK 17+ (JAVAC env var or the default JDK 21 path).
import json
import glob, os, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.environ.get('PROMINENCE_MC')  # minecraft/ folder of an instance with Prominence II 4.1.11 + this addon (read only)
if not MC or not os.path.isdir(os.path.join(MC, 'mods')):
    raise SystemExit('set PROMINENCE_MC to the minecraft folder of a Prominence II 4.1.11 instance with the addon installed')
LIBS = os.environ.get('PRISM_LIBRARIES') or os.path.abspath(os.path.join(MC, '..', '..', '..', 'libraries'))  # PrismLauncher/libraries
JAVAC = os.environ.get('JAVAC', 'javac')
_VER = json.load(open(os.path.join(HERE, 'resources', 'fabric.mod.json'), encoding='utf-8'))['version']
OUT = os.path.join(HERE, '..', '..', 'build', 'libs', 'prominence-ru-' + _VER + '.jar')
os.makedirs(os.path.dirname(OUT), exist_ok=True)


def newest(pattern):
    found = sorted(glob.glob(pattern, recursive=True))
    if not found:
        sys.exit('missing: ' + pattern)
    return found[-1]


def nested(jar, inner):
    # MixinExtras only exists jar-in-jar inside other mods; extract it for javac
    # inner may be a glob ('META-INF/jars/mixinextras-fabric-*.jar'): mods update their nested copies
    import fnmatch
    with zipfile.ZipFile(jar) as z:
        names = sorted(n for n in z.namelist() if fnmatch.fnmatch(n, inner))
        if not names:
            raise KeyError('no %s in %s' % (inner, jar))
        out = os.path.join(tempfile.gettempdir(), os.path.basename(names[-1]))
        with open(out, 'wb') as f:
            f.write(z.read(names[-1]))
    return out


cp = [
    newest(os.path.join(MC, '.fabric', 'remappedJars', 'minecraft-1.20.1-*', 'client-intermediary.jar')),
    newest(os.path.join(LIBS, 'net', 'fabricmc', 'sponge-mixin', '*', '*.jar')),
    newest(os.path.join(LIBS, 'net', 'fabricmc', 'fabric-loader', '*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'google', 'code', 'gson', 'gson', '2.10*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'mojang', 'datafixerupper', '*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'mojang', 'brigadier', '*', '*.jar')),
    newest(os.path.join(LIBS, 'org', 'ow2', 'asm', 'asm', '9*', 'asm-9*.jar')),
    newest(os.path.join(LIBS, 'org', 'ow2', 'asm', 'asm-tree', '9*', 'asm-tree-9*.jar')),
    newest(os.path.join(LIBS, 'org', 'apache', 'logging', 'log4j', 'log4j-api', '*', 'log4j-api-*.jar')),
    newest(os.path.join(MC, 'mods', 'fancymenu_fabric_*.jar')),
    newest(os.path.join(MC, 'mods', 'ftb-quests-fabric-*.jar')),
    nested(newest(os.path.join(MC, 'mods', 'fabric-api-*.jar')), 'META-INF/jars/fabric-resource-loader-v0-*.jar'),
    nested(newest(os.path.join(MC, 'mods', 'fabric-api-*.jar')), 'META-INF/jars/fabric-api-base-*.jar'),
    nested(newest(os.path.join(MC, 'mods', 'Enhanced-Celestials-2-Core-Fabric-*.jar')), 'META-INF/jars/mixinextras-fabric-*.jar'),
]
srcs = glob.glob(os.path.join(HERE, 'src', '**', '*.java'), recursive=True)
tmp = tempfile.mkdtemp(prefix='ru_translation_')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'scripts'))
import ru_mod_pack  # noqa: E402


def _zinfo(arc):
    info = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))  # reproducible: same bytes for the same sources
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    return info


try:
    classes = os.path.join(tmp, 'classes')
    argfile = os.path.join(tmp, 'args.txt')
    with open(argfile, 'w', encoding='utf-8') as f:
        f.write('--release 17\n-proc:none\n-nowarn\n-encoding UTF-8\n-d "%s"\n-cp "%s"\n' % (classes.replace('\\', '/'), ';'.join(cp).replace('\\', '/')))
        f.writelines('"%s"\n' % s.replace('\\', '/') for s in srcs)
    r = subprocess.run([JAVAC, '@' + argfile], capture_output=True, text=True)
    if r.returncode:
        sys.exit('javac failed:\n' + r.stdout + r.stderr)
    entries = {}
    for base in (classes, os.path.join(HERE, 'resources')):
        for root, _, files in os.walk(base):
            for fn in files:
                p = os.path.join(root, fn)
                entries[os.path.relpath(p, base).replace('\\', '/')] = open(p, 'rb').read()
    entries.update(ru_mod_pack.files())
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc in sorted(entries):
            z.writestr(_zinfo(arc), entries[arc])
    print('built', OUT, os.path.getsize(OUT), 'bytes,', len(entries), 'entries')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
