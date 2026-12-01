"""Build the addon tools (no dependencies, Java 17 bytecode):
  build/libs/prominence-addon.jar   launcher = the Prism pre-launch command, and the installer window when it is opened
                                    by a double click (entry class Boot built for Java 8: it finds a Java 17+ for the
                                    rest); carries the official packwiz-installer-bootstrap.jar (MIT) unchanged and the
                                    FlatLaf classes (Apache 2.0), both pinned by SHA-256 (downloaded once into build/cache/)
  build/libs/addon-core.jar         core, installed and updated by packwiz into minecraft/prominence-addon/
  python scripts/build_tools.py [--pack=<url of pack.toml baked into the launcher>]
env JAVAC / JAR: tool paths (default: javac / jar on PATH)."""
import hashlib, os, re, shutil, subprocess, sys, tempfile, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'build', 'libs')
JAVAC = os.environ.get('JAVAC', 'javac')
PACK = next((a[7:] for a in sys.argv[1:] if a.startswith('--pack=')),
            'https://raw.githubusercontent.com/DoShyRaGg/prominence2-ru-addon/main/pack/pack.toml')


def build(name, src, main, extra=None, src8=None, libs=None):
    """libs: {jar path: {entry renames}}: compiled against and merged into the jar (classes as they are)"""
    tmp = tempfile.mkdtemp()
    files = [os.path.join(r, f) for r, _, fs in os.walk(src) for f in fs if f.endswith('.java')]
    cp = ['-cp', os.pathsep.join(libs)] if libs else []
    subprocess.run([JAVAC, '--release', '17', '-encoding', 'UTF-8', '-nowarn', '-d', tmp] + cp + files, check=True)
    if src8:  # the entry class, loadable by an old Java 8 that opens jars on a double click
        files8 = [os.path.join(r, f) for r, _, fs in os.walk(src8) for f in fs if f.endswith('.java')]
        subprocess.run([JAVAC, '--release', '8', '-encoding', 'UTF-8', '-nowarn', '-Xlint:-options', '-d', tmp] + files8, check=True)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, name)
    def put(z, arc, data):  # reproducible entries: fixed time and mode
        info = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, data)

    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        # Multi-Release: FlatLaf has Java 9+ variants of a few classes
        put(z, 'META-INF/MANIFEST.MF', f'Manifest-Version: 1.0\nMain-Class: {main}\n' + ('Multi-Release: true\n' if libs else ''))
        for r, _, fs in sorted(os.walk(tmp)):
            for f in sorted(fs):
                p = os.path.join(r, f)
                put(z, os.path.relpath(p, tmp).replace('\\', '/'), open(p, 'rb').read())
        for n, data in sorted((extra or {}).items()):
            put(z, n, data)
        for lib, renames in (libs or {}).items():
            lz = zipfile.ZipFile(lib)
            for n in sorted(lz.namelist()):
                if n.endswith('/') or n == 'META-INF/MANIFEST.MF':
                    continue
                put(z, renames.get(n, n), lz.read(n))
    shutil.rmtree(tmp)
    print('built', os.path.normpath(out), os.path.getsize(out), 'bytes')


BOOT_URL = 'https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar'
BOOT_SHA256 = 'a8fbb24dc604278e97f4688e82d3d91a318b98efc08d5dbfcbcbcab6443d116c'


FLATLAF_URL = 'https://repo1.maven.org/maven2/com/formdev/flatlaf/3.8/flatlaf-3.8.jar'
FLATLAF_SHA256 = '8d8489dee6b9512a669be7670fd2d010f6a7dcfb23b622329ce3c61f8529e76b'


def pinned(url, sha256, name):
    """a third-party jar, downloaded once into build/cache/ and used only with the pinned SHA-256"""
    p = os.path.join(HERE, '..', 'build', 'cache', name)
    if not os.path.exists(p) or hashlib.sha256(open(p, 'rb').read()).hexdigest() != sha256:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != sha256:
            raise SystemExit(name + ': SHA-256 differs from the pinned one, not used')
        open(p, 'wb').write(data)
    return p


def bootstrap():
    """the official packwiz-installer-bootstrap.jar, byte for byte (anyone can compare it with the release)"""
    return open(pinned(BOOT_URL, BOOT_SHA256, 'packwiz-installer-bootstrap-0.0.3.jar'), 'rb').read()


NOTICES = '''Prominence II addon launcher (MIT, see LICENSE in the repository) carries, unchanged:

FlatLaf 3.8  (classes com/formdev/flatlaf/**, the installer window's look)
  https://www.formdev.com/flatlaf/  Copyright 2019-2026 FormDev Software GmbH
  Apache License 2.0, full text: META-INF/licenses/flatlaf-LICENSE.txt
  SHA-256 of flatlaf-3.8.jar (Maven Central) ''' + FLATLAF_SHA256 + '''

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

build('prominence-addon.jar', os.path.join(HERE, 'addon-tool', 'launcher', 'src'), 'prominence.addon.Boot',
      {'prominence-addon.properties': f'# pack.toml of the addon (override: prominence-addon.properties next to the jar, or --pack=)\npack={PACK}\n',
       'bundled/packwiz-installer-bootstrap.jar': bootstrap(),
       'META-INF/THIRD_PARTY_NOTICES.txt': NOTICES},
      src8=os.path.join(HERE, 'addon-tool', 'launcher', 'boot'),
      libs={pinned(FLATLAF_URL, FLATLAF_SHA256, 'flatlaf-3.8.jar'): {'META-INF/LICENSE': 'META-INF/licenses/flatlaf-LICENSE.txt'}})
# the core reports the addon version it was built for (pack.toml), not a number in the code
VERSION = re.search(r'^version = "([^"]+)"', open(os.path.join(HERE, '..', 'pack', 'pack.toml'), encoding='utf-8').read(), re.M).group(1)
build('addon-core.jar', os.path.join(HERE, 'addon-tool', 'core', 'src'), 'prominence.addon.core.Core',
      {'prominence/addon/core/version.txt': VERSION + '\n'})
