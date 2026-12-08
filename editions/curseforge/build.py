# build.py: the CurseForge edition (mod prominence_ru) -> editions/curseforge/build/prominence-ru-<addon version>.jar.
# Everything comes from the base through edition.py: the generated shared classes + the edition's glue (javac like
# mods-src/perf_fixes/build.py), the Russian packs, fabric.mod.json with the pack.toml version, and build.json (the
# fingerprint CI compares with the current base). Not build/libs: release_entries.py turns every jar there into a
# packwiz entry of the addon, and the edition is not part of the addon.
# No Gradle: javac against the intermediary Minecraft jar Fabric Loader caches in .fabric/remappedJars,
# so the sources use intermediary names (class_xxxx/method_xxxx) and the mixins use remap = false.
# Also writes <jar>.sha256 (sha256sum format) for the release.
# Run from anywhere; needs JDK 17+ (JAVAC env var or javac on PATH).
import glob, hashlib, json, os, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edition  # noqa: E402

MC = os.environ.get('PROMINENCE_MC')  # minecraft/ folder of an instance with Prominence II (read only)
if not MC or not os.path.isdir(os.path.join(MC, 'mods')):
    raise SystemExit('set PROMINENCE_MC to the minecraft folder of a Prominence II instance (FancyMenu, FTB Quests, Fabric API)')
LIBS = os.environ.get('PRISM_LIBRARIES') or os.path.abspath(os.path.join(MC, '..', '..', '..', 'libraries'))  # PrismLauncher/libraries
JAVAC = os.environ.get('JAVAC', 'javac')
OUT = os.path.join(HERE, 'build', 'prominence-ru-' + edition.version() + '.jar')


def newest(pattern):
    found = sorted(glob.glob(pattern, recursive=True))
    if not found:
        sys.exit('missing: ' + pattern)
    return found[-1]


def nested(jar, inner):
    # MixinExtras and the Fabric API modules only exist jar-in-jar; extract them for javac
    import fnmatch
    with zipfile.ZipFile(jar) as z:
        names = sorted(n for n in z.namelist() if fnmatch.fnmatch(n, inner))
        if not names:
            raise KeyError('no %s in %s' % (inner, jar))
        out = os.path.join(tempfile.gettempdir(), os.path.basename(names[-1]))
        with open(out, 'wb') as f:
            f.write(z.read(names[-1]))
    return out


def _zinfo(arc):
    info = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))  # reproducible: same bytes for the same inputs
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    return info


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

errors = edition.check()
if errors:
    sys.exit('\n'.join('ERROR ' + e for e in errors))
src, files = edition.sources(), edition.files()
info = edition.build_info(src, files)
tmp = tempfile.mkdtemp(prefix='prominence_ru_')
try:
    srcdir, classes = os.path.join(tmp, 'src'), os.path.join(tmp, 'classes')
    paths = []
    for rel, text in src.items():
        p = os.path.join(srcdir, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        paths.append(p)
    argfile = os.path.join(tmp, 'args.txt')
    with open(argfile, 'w', encoding='utf-8') as f:
        f.write('--release 17\n-proc:none\n-nowarn\n-encoding UTF-8\n-d "%s"\n-cp "%s"\n' % (classes.replace('\\', '/'), ';'.join(cp).replace('\\', '/')))
        f.writelines('"%s"\n' % s.replace('\\', '/') for s in sorted(paths))
    r = subprocess.run([JAVAC, '@' + argfile], capture_output=True, text=True)
    if r.returncode:
        sys.exit('javac failed:\n' + r.stdout + r.stderr)
    entries = dict(files)
    for root, _, names in os.walk(classes):
        for fn in names:
            p = os.path.join(root, fn)
            entries[os.path.relpath(p, classes).replace('\\', '/')] = open(p, 'rb').read()
    entries[edition.BUILD_INFO] = (json.dumps(info, indent=2) + '\n').encode('utf-8')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc in sorted(entries):
            z.writestr(_zinfo(arc), entries[arc])
    sha = hashlib.sha256(open(OUT, 'rb').read()).hexdigest()
    # <jar>.sha256 goes into the release next to the jar; the Edition CurseForge workflow checks the pair (sha256sum -c)
    with open(OUT + '.sha256', 'w', encoding='ascii', newline='\n') as f:
        f.write(f'{sha}  {os.path.basename(OUT)}\n')
    print('built', OUT, os.path.getsize(OUT), 'bytes,', len(entries), 'entries, sources', info['sources_sha256'][:12], 'sha256', sha)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
