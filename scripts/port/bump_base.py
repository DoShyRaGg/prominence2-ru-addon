"""bump_base.py: the addon's base version in every place that names it (step 3.2 of docs/PORTING.md).

  python scripts/port/bump_base.py --old 4.1.11 --new 4.1.12 --id <Modrinth version id> --last v1.4.3 [--addon 1.4.4] [--go]

- pack/pack.toml: version <addon>+NEW. The addon number stays as it is unless --addon is given: it changes only when
  the translation or the addon itself changes (docs/PORTING.md, step 7)
- README.md / README.ru.md: the base in the intro, install steps and requirements; the pin list of the version line
  gets "<last> for OLD"
- docs/CHANGES(.ru).md title, MODS generator link (Modrinth version page), remove-list comments, BASE_VERSION of the
  installer, the build.py / gen_*.py usage notes
Dry run by default (prints what changes). Run scripts/gen_mods_md.py afterwards."""
import argparse, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
PLAIN = ['docs/CHANGES.md', 'docs/CHANGES.ru.md', 'pack/prominence-addon/remove-list.json', 'scripts/gen_addon_data.py', 'scripts/gen_keys.py',
         'scripts/addon-tool/launcher/src/prominence/addon/Prism.java'] + ['mods-src/%s/build.py' % m for m in (
          'anvil', 'iris_dh_fix', 'perf_fixes', 'seasonal_unlock', 'smooth', 'tacz_scaling', 'tooltips', 'trims')]


def main():
    ap = argparse.ArgumentParser()
    for x in ('--old', '--new', '--id', '--last'):
        ap.add_argument(x, required=True)
    ap.add_argument('--addon', help='new addon number; default: the current one (only the part after + changes)')
    ap.add_argument('--go', action='store_true')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    O, N = re.escape(a.old), a.new
    changes = {}

    def sub(rel, fn):
        p = os.path.join(ROOT, rel)
        raw = open(p, 'rb').read().decode('utf-8')
        new = fn(raw)
        if new != raw:
            changes[rel] = (raw, new)

    # plain files: the old base number where it stands as a version (not inside a longer number)
    for rel in PLAIN:
        sub(rel, lambda t: re.sub(r'(?<![\d.])%s(?![\d])' % O, N, t)
            .replace('(OBE, в сборке с %s)' % N, '(OBE, в сборке с 4.1.10)').replace('(OBE, in the pack since %s)' % N, '(OBE, in the pack since 4.1.10)'))
    sub('scripts/gen_mods_md.py', lambda t: re.sub(r'\[Prominence II: Hasturian Era %s\]\(https://modrinth\.com/modpack/prominence-2-fabric/version/[A-Za-z0-9]+\)' % O,
                                                    '[Prominence II: Hasturian Era %s](https://modrinth.com/modpack/prominence-2-fabric/version/%s)' % (N, a.id), t))
    # MODS.md itself: only the base link (a full gen_mods_md.py run also lists the lite-only FTB jars)
    for rel in ('MODS.md', 'MODS.ru.md'):
        sub(rel, lambda t: re.sub(r'\[Prominence II: Hasturian Era %s\]\(https://modrinth\.com/modpack/prominence-2-fabric/version/[A-Za-z0-9]+\)' % O,
                                  '[Prominence II: Hasturian Era %s](https://modrinth.com/modpack/prominence-2-fabric/version/%s)' % (N, a.id), t))
    # the CurseForge page: "Prominence II <old>" only (the version example `1.5.1+4.1.11` stays)
    sub('editions/curseforge/page/description.md', lambda t: re.sub(r'(Prominence II %s)(?![\d])' % O, 'Prominence II ' + N, t))

    def readme(t, ru):
        lines = t.split('\n')
        out = []
        for l in lines:
            if l.startswith('- Addon and pack versions:') or l.startswith('- Версии аддона и сборки:'):
                if ru:
                    l = re.sub(r'\(([^()]*v[\d.+]+ для [\d.]+)\)\.$', lambda m: '(%s, %s для %s).' % (m.group(1), a.last, a.old), l)
                else:
                    l = re.sub(r'\(([^()]*v[\d.+]+ for [\d.]+)\)\.$', lambda m: '(%s, %s for %s).' % (m.group(1), a.last, a.old), l)
            else:
                l = re.sub(r'(?<![\d.])%s(?![\d])' % O, N, l)
            out.append(l)
        return '\n'.join(out)
    def pack_version(t):
        m = re.search(r'^version = "([^"+]+)\+%s"' % O, t, re.M)
        if not m:
            sys.exit('pack/pack.toml: no version "<addon>+%s"' % a.old)
        return t[:m.start()] + 'version = "%s+%s"' % (a.addon or m.group(1), N) + t[m.end():]
    sub('pack/pack.toml', pack_version)
    sub('README.md', lambda t: readme(t, False))
    sub('README.ru.md', lambda t: readme(t, True))

    for rel, (raw, new) in changes.items():
        ol, nl = raw.split('\n'), new.split('\n')
        print('== %s' % rel)
        for x, y in zip(ol, nl):
            if x != y:
                print('  - ' + x.strip()[:150])
                print('  + ' + y.strip()[:150])
    if a.go:
        for rel, (raw, new) in changes.items():
            open(os.path.join(ROOT, rel), 'wb').write(new.encode('utf-8'))
        print('written: %d files' % len(changes))
    else:
        print('DRY RUN: %d files (add --go)' % len(changes))


if __name__ == '__main__':
    main()
