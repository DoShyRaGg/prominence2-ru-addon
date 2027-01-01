# build.py: compile the client performance/stability fixes into mods/prominence-perf-fixes-1.0.0.jar (copy of tacz_scaling/build.py).
# No Gradle: javac against the intermediary Minecraft jar Fabric Loader caches in .fabric/remappedJars,
# so the sources use intermediary names (class_xxxx/method_xxxx) and the mixins use remap = false.
# Run from anywhere; needs JDK 17+ (JAVAC env var or the default JDK 21 path).
import json
import glob, os, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.environ.get('PROMINENCE_MC')  # minecraft/ folder of an instance with Prominence II 4.3.1 + this addon (read only)
if not MC or not os.path.isdir(os.path.join(MC, 'mods')):
    raise SystemExit('set PROMINENCE_MC to the minecraft folder of a Prominence II 4.3.1 instance with the addon installed')
# LambDynLights left the base in 4.3.0 (our mixins on it stay for older bases): a folder with its jar, if the instance has none
LDL_DIR = os.environ.get('PROMINENCE_LDL_DIR') or os.path.join(MC, 'mods')
LIBS = os.environ.get('PRISM_LIBRARIES') or os.path.abspath(os.path.join(MC, '..', '..', '..', 'libraries'))  # PrismLauncher/libraries
JAVAC = os.environ.get('JAVAC', 'javac')
_VER = json.load(open(os.path.join(HERE, 'resources', 'fabric.mod.json'), encoding='utf-8'))['version']
OUT = os.path.join(HERE, '..', '..', 'build', 'libs', 'prominence-perf-fixes-' + _VER + '.jar')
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
    newest(os.path.join(LIBS, 'com', 'mojang', 'datafixerupper', '*', '*.jar')),  # Registry implements Keyable (TrimFilter)
    newest(os.path.join(LIBS, 'org', 'ow2', 'asm', 'asm', '9*', 'asm-9*.jar')),
    newest(os.path.join(LIBS, 'org', 'ow2', 'asm', 'asm-tree', '9*', 'asm-tree-9*.jar')),
    newest(os.path.join(LIBS, 'org', 'apache', 'logging', 'log4j', 'log4j-api', '*', 'log4j-api-*.jar')),
    newest(os.path.join(MC, 'mods', 'fancymenu_fabric_*.jar')),
    newest(os.path.join(MC, 'mods', 'reactivemusic-*.jar')),
    newest(os.path.join(MC, 'mods', 'ftb-quests-fabric-*.jar')),  # FtbQuestDescriptionMixin calls TextUtils.parseRawText
    newest(os.path.join(MC, 'mods', 'iris-*.jar')),
    newest(os.path.join(MC, 'mods', 'SubtleEffects-fabric-*.jar')),
    nested(newest(os.path.join(MC, 'mods', 'Enhanced-Celestials-2-Core-Fabric-*.jar')), 'META-INF/jars/mixinextras-fabric-*.jar'),
    newest(os.path.join(LIBS, 'it', 'unimi', 'dsi', 'fastutil', '8.5.9', '*.jar')) or newest(os.path.join(LIBS, 'it', 'unimi', 'dsi', 'fastutil', '*', '*.jar')),
    newest(os.path.join(LDL_DIR, 'lambdynamiclights-*.jar')),
    nested(newest(os.path.join(LDL_DIR, 'lambdynamiclights-*.jar')), 'META-INF/jars/lambdynamiclights-api-*.jar'),
    newest(os.path.join(LIBS, 'com', 'mojang', 'brigadier', '*', '*.jar')),  # Text extends brigadier Message (TierifyReforgeSoundMixin)
    # CreateEmiDrainMixin (1.3.0): porting lib transfer (nested in Create) + Fabric transfer API (nested in fabric-api)
    nested(newest(os.path.join(MC, 'mods', 'create-fabric-*.jar')), 'META-INF/jars/transfer-*.jar'),
    nested(newest(os.path.join(MC, 'mods', 'fabric-api-*.jar')), 'META-INF/jars/fabric-transfer-api-v1-*.jar'),
    nested(newest(os.path.join(MC, 'mods', 'fabric-api-*.jar')), 'META-INF/jars/fabric-api-base-*.jar'),
]
srcs = glob.glob(os.path.join(HERE, 'src', '**', '*.java'), recursive=True)
tmp = tempfile.mkdtemp(prefix='perf_fixes_')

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
        # -proc:none: the Mixin jar ships an obfuscation annotation processor (needs ASM, makes refmaps we don't use)
        f.write('--release 17\n-proc:none\n-nowarn\n-encoding UTF-8\n-d "%s"\n-cp "%s"\n' % (classes.replace('\\', '/'), ';'.join(cp).replace('\\', '/')))
        f.writelines('"%s"\n' % s.replace('\\', '/') for s in srcs)
    r = subprocess.run([JAVAC, '@' + argfile], capture_output=True, text=True)
    if r.returncode:
        sys.exit('javac failed:\n' + r.stdout + r.stderr)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in sorted(os.walk(classes)):
            for fn in sorted(files):
                p = os.path.join(root, fn)
                _zput(z, p, os.path.relpath(p, classes).replace('\\', '/'))
        res = os.path.join(HERE, 'resources')
        for root, _, files in sorted(os.walk(res)):  # recursive since 2026-11-25 (assets/prominence_perf_fixes/lang)
            for fn in sorted(files):
                p = os.path.join(root, fn)
                _zput(z, p, os.path.relpath(p, res).replace('\\', '/'))
    print('built', OUT, os.path.getsize(OUT), 'bytes')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
