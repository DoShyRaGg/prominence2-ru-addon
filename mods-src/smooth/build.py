# build.py: compile the stutter fixes + freeze recorder into mods/prominence-smooth-1.0.0.jar.
# No Gradle: javac against the intermediary Minecraft jar Fabric Loader caches in .fabric/remappedJars,
# so the sources use intermediary names (class_xxxx/method_xxxx) and the mixins use remap = false.
# Run from anywhere; needs JDK 17+ (JAVAC env var or the default JDK 21 path). Close the game first (the jar is locked).
import json
import glob, os, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.environ.get('PROMINENCE_MC')  # minecraft/ folder of an instance with Prominence II 4.1.12 + this addon (read only)
if not MC or not os.path.isdir(os.path.join(MC, 'mods')):
    raise SystemExit('set PROMINENCE_MC to the minecraft folder of a Prominence II 4.1.12 instance with the addon installed')
LIBS = os.environ.get('PRISM_LIBRARIES') or os.path.abspath(os.path.join(MC, '..', '..', '..', 'libraries'))  # PrismLauncher/libraries
JAVAC = os.environ.get('JAVAC', 'javac')
_VER = json.load(open(os.path.join(HERE, 'resources', 'fabric.mod.json'), encoding='utf-8'))['version']
OUT = os.path.join(HERE, '..', '..', 'build', 'libs', 'prominence-smooth-' + _VER + '.jar')
os.makedirs(os.path.dirname(OUT), exist_ok=True)


def newest(pattern):
    found = sorted(glob.glob(pattern, recursive=True))
    if not found:
        sys.exit('missing: ' + pattern)
    return found[-1]


cp = [
    newest(os.path.join(MC, '.fabric', 'remappedJars', 'minecraft-1.20.1-*', 'client-intermediary.jar')),
    newest(os.path.join(LIBS, 'net', 'fabricmc', 'sponge-mixin', '*', '*.jar')),
    newest(os.path.join(LIBS, 'net', 'fabricmc', 'fabric-loader', '*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'google', 'code', 'gson', 'gson', '2.10*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'mojang', 'datafixerupper', '*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'mojang', 'brigadier', '*', '*.jar')),
    newest(os.path.join(LIBS, 'com', 'mojang', 'authlib', '*', '*.jar')),
    # compile-only: mods whose classes the compat fixes call (the mixins skip quietly if a mod is missing)
    newest(os.path.join(MC, 'mods', 'Block Swap-fabric-*.jar')),
    newest(os.path.join(MC, 'mods', 'collective-*.jar')),
    newest(os.path.join(MC, 'mods', 'SereneSeasons-fabric-*.jar')),
    newest(os.path.join(LIBS, 'com', 'google', 'guava', 'guava', '32*', '*.jar')),
    newest(os.path.join(MC, 'mods', 'ftb-chunks-fabric-*.jar')),
    newest(os.path.join(MC, 'mods', 'DistantHorizons-*.jar')),
    newest(os.path.join(MC, 'mods', 'ftb-library-fabric-*.jar')),
    newest(os.path.join(LIBS, 'it', 'unimi', 'dsi', 'fastutil', '*', '*.jar')),
    # LWJGL of the game (1.20.1 = 3.3.1): GL_NVX_gpu_memory_info query
    newest(os.path.join(LIBS, 'org', 'lwjgl', 'lwjgl', '3.3.1', 'lwjgl-3.3.1.jar')),
    newest(os.path.join(LIBS, 'org', 'lwjgl', 'lwjgl-opengl', '3.3.1', 'lwjgl-opengl-3.3.1.jar')),
    # JNA of the game (1.20.1 = 5.12.1): laptop power state
    newest(os.path.join(LIBS, 'net', 'java', 'dev', 'jna', 'jna', '5.12.1', 'jna-5.12.1.jar')),
    newest(os.path.join(LIBS, 'net', 'java', 'dev', 'jna', 'jna-platform', '5.12.1', 'jna-platform-5.12.1.jar')),
]
srcs = glob.glob(os.path.join(HERE, 'src', '**', '*.java'), recursive=True)
tmp = tempfile.mkdtemp(prefix='smooth_')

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
    r = subprocess.run([JAVAC, '@' + argfile], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        sys.exit('javac failed:\n' + r.stdout + r.stderr)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in sorted(os.walk(classes)):
            for fn in sorted(files):
                p = os.path.join(root, fn)
                _zput(z, p, os.path.relpath(p, classes).replace('\\', '/'))
        res = os.path.join(HERE, 'resources')
        for fn in os.listdir(res):
            z.write(os.path.join(res, fn), fn)
    print('built', OUT, os.path.getsize(OUT), 'bytes')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
