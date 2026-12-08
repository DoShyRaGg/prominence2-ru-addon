"""Write packwiz url entries (pack/mods/*.pw.toml, pack/prominence-addon/addon-core.pw.toml) for the jars in build/libs
that go to GitHub Releases, with sha512, then run `packwiz refresh`.
  python scripts/release_entries.py --owner <github user/org> --repo <repo> [--tag vX.Y.Z]
The launcher (prominence-addon.jar) is not a packwiz entry: players put it into the instance once."""
import argparse, glob, hashlib, json, os, re, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
ap = argparse.ArgumentParser()
ap.add_argument('--owner', default='DoShyRaGg')
ap.add_argument('--repo', default='prominence2-ru-addon')
ap.add_argument('--tag', default='v1.1.0')
a = ap.parse_args()
base = f'https://github.com/{a.owner}/{a.repo}/releases/download/{a.tag}/'
libs = os.path.join(ROOT, 'build', 'libs')

# newest build of each of our mods
mods = {}
for f in sorted(glob.glob(os.path.join(libs, 'prominence-*.jar'))):
    name = os.path.basename(f)
    if name == 'prominence-addon.jar' or name.startswith('prominence-ru-'):
        continue  # the launcher is not a packwiz entry; prominence-ru is the CurseForge edition, not part of the addon
    j = json.loads(zipfile.ZipFile(f).read('fabric.mod.json'))
    slug = name.rsplit('-', 1)[0]
    if slug not in mods or tuple(map(int, re.findall(r'\d+', j['version']))) > mods[slug][1]:
        mods[slug] = (f, tuple(map(int, re.findall(r'\d+', j['version']))), j)
for old in glob.glob(os.path.join(ROOT, 'pack', 'mods', 'prominence-*.pw.toml')):
    os.remove(old)
for slug, (f, _, j) in sorted(mods.items()):
    side = {'client': 'client', 'server': 'server'}.get(j.get('environment', '*'), 'both')
    sha = hashlib.sha512(open(f, 'rb').read()).hexdigest()
    open(os.path.join(ROOT, 'pack', 'mods', slug + '.pw.toml'), 'w', encoding='utf-8', newline='\n').write(
        f'name = "{j.get("name", j["id"])}"\nfilename = "{os.path.basename(f)}"\nside = "{side}"\n\n[download]\n'
        f'url = "{base}{os.path.basename(f)}"\nhash-format = "sha512"\nhash = "{sha}"\n')
    print('mod ', os.path.basename(f), side)
core = os.path.join(libs, 'addon-core.jar')
sha = hashlib.sha512(open(core, 'rb').read()).hexdigest()
open(os.path.join(ROOT, 'pack', 'prominence-addon', 'addon-core.pw.toml'), 'w', encoding='utf-8', newline='\n').write(
    f'name = "Prominence addon core"\nfilename = "addon-core.jar"\nside = "client"\n\n[download]\n'
    f'url = "{base}addon-core.jar"\nhash-format = "sha512"\nhash = "{sha}"\n')
print('core addon-core.jar')
pw = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')), 'go', 'bin', 'packwiz.exe')
subprocess.run([pw if os.path.exists(pw) else 'packwiz', 'refresh'], cwd=os.path.join(ROOT, 'pack'), check=True, stdin=subprocess.DEVNULL)
subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'gen_lite.py')], check=True)  # the lite entry point follows the index
