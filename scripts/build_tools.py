"""Build the addon tools (no dependencies, Java 17 bytecode):
  build/libs/prominence-addon.jar   launcher = the Prism pre-launch command, and the installer window when it is opened
                                    by a double click; carries the official packwiz-installer-bootstrap.jar (MIT)
                                    unchanged, pinned by SHA-256 (downloaded once into build/cache/)
  build/libs/addon-core.jar         core, installed and updated by packwiz into minecraft/prominence-addon/
  python scripts/build_tools.py [--pack=<url of pack.toml baked into the launcher>]
env JAVAC / JAR: tool paths (default: javac / jar on PATH)."""
import hashlib, os, re, shutil, subprocess, sys, tempfile, urllib.request, zipfile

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


BOOT_URL = 'https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar'
BOOT_SHA256 = 'a8fbb24dc604278e97f4688e82d3d91a318b98efc08d5dbfcbcbcab6443d116c'


def bootstrap():
    """the official packwiz-installer-bootstrap.jar, byte for byte (anyone can compare it with the release)"""
    p = os.path.join(HERE, '..', 'build', 'cache', 'packwiz-installer-bootstrap-0.0.3.jar')
    if not os.path.exists(p) or hashlib.sha256(open(p, 'rb').read()).hexdigest() != BOOT_SHA256:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with urllib.request.urlopen(BOOT_URL, timeout=60) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != BOOT_SHA256:
            raise SystemExit('packwiz-installer-bootstrap.jar: SHA-256 differs from the pinned one, not used')
        open(p, 'wb').write(data)
    return open(p, 'rb').read()


NOTICES = '''Prominence II addon launcher (MIT, see LICENSE in the repository) carries, unchanged:

bundled/packwiz-installer-bootstrap.jar  v0.0.3
  https://github.com/packwiz/packwiz-installer-bootstrap  (MIT License, Copyright (c) 2019; author comp500)
  SHA-256 ''' + BOOT_SHA256 + '''
  It contains minimal-json 0.9.5 (MIT License, Copyright (c) 2013, 2014 EclipseSource) and
  Apache Commons CLI 1.4 (Apache License 2.0; its LICENSE.txt and NOTICE.txt are inside that jar, META-INF/).

MIT License: Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction, including without
limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above
copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
'''

build('prominence-addon.jar', os.path.join(HERE, 'addon-tool', 'launcher', 'src'), 'prominence.addon.Launcher',
      {'prominence-addon.properties': f'# pack.toml of the addon (override: prominence-addon.properties next to the jar, or --pack=)\npack={PACK}\n',
       'bundled/packwiz-installer-bootstrap.jar': bootstrap(),
       'META-INF/THIRD_PARTY_NOTICES.txt': NOTICES})
# the core reports the addon version it was built for (pack.toml), not a number in the code
VERSION = re.search(r'^version = "([^"]+)"', open(os.path.join(HERE, '..', 'pack', 'pack.toml'), encoding='utf-8').read(), re.M).group(1)
build('addon-core.jar', os.path.join(HERE, 'addon-tool', 'core', 'src'), 'prominence.addon.core.Core',
      {'prominence/addon/core/version.txt': VERSION + '\n'})
