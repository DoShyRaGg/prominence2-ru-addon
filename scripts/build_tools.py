"""Build the addon tools (no dependencies, Java 17 bytecode):
  build/libs/prominence-addon.jar   launcher = the Prism pre-launch command (players put it in the instance once)
  build/libs/addon-core.jar         core, installed and updated by packwiz into minecraft/prominence-addon/
  python scripts/build_tools.py [--pack=<url of pack.toml baked into the launcher>]
env JAVAC / JAR: tool paths (default: javac / jar on PATH)."""
import os, re, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'build', 'libs')
JAVAC = os.environ.get('JAVAC', 'javac')
PACK = next((a[7:] for a in sys.argv[1:] if a.startswith('--pack=')),
            'https://raw.githubusercontent.com/DoShyRaGg/prominence2-ru-addon/main/pack/pack.toml')


def build(name, src, main, extra=None):
    tmp = tempfile.mkdtemp()
    files = [os.path.join(r, f) for r, _, fs in os.walk(src) for f in fs if f.endswith('.java')]
    subprocess.run([JAVAC, '--release', '17', '-encoding', 'UTF-8', '-nowarn', '-d', tmp] + files, check=True)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, name)
    def put(z, arc, data):  # reproducible entries: fixed time and mode
        info = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, data)

    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        put(z, 'META-INF/MANIFEST.MF', f'Manifest-Version: 1.0\nMain-Class: {main}\n')
        for r, _, fs in sorted(os.walk(tmp)):
            for f in sorted(fs):
                p = os.path.join(r, f)
                put(z, os.path.relpath(p, tmp).replace('\\', '/'), open(p, 'rb').read())
        for n, data in sorted((extra or {}).items()):
            put(z, n, data)
    shutil.rmtree(tmp)
    print('built', os.path.normpath(out), os.path.getsize(out), 'bytes')


build('prominence-addon.jar', os.path.join(HERE, 'addon-tool', 'launcher', 'src'), 'prominence.addon.Launcher',
      {'prominence-addon.properties': f'# pack.toml of the addon (override: prominence-addon.properties next to the jar, or --pack=)\npack={PACK}\n'})
# the core reports the addon version it was built for (pack.toml), not a number in the code
VERSION = re.search(r'^version = "([^"]+)"', open(os.path.join(HERE, '..', 'pack', 'pack.toml'), encoding='utf-8').read(), re.M).group(1)
build('addon-core.jar', os.path.join(HERE, 'addon-tool', 'core', 'src'), 'prominence.addon.core.Core',
      {'prominence/addon/core/version.txt': VERSION + '\n'})
