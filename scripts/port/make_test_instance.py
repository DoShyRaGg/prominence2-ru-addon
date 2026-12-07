"""make_test_instance.py: a NEW Prism instance from an original Prominence II .mrpack, the way Prism's import makes it
(overrides + index files from the Modrinth CDN, sha512 checked, the Fabric Loader the .mrpack asks for), plus the
addon launcher and its pre-launch command. Never touches an existing instance (refuses if the folder exists).

  python scripts/port/make_test_instance.py <name> --mrpack <file> --prism <Prism folder> [--pack <url of pack.toml>]
         [--launcher build/libs/prominence-addon.jar] [--template <instance folder>] [--memory 10240]

--pack: the addon pack the launcher installs (a local `packwiz serve` URL, a commit-pinned raw URL, or "default" = the
        URL baked into the launcher). Without --launcher no addon is set up (a clean base instance).
--template: an instance whose Java settings to copy (JavaPath etc.); IgnoreJavaCompatibility is always set, else Prism
        silently refuses Java 21 for this Minecraft version."""
import argparse, concurrent.futures, hashlib, json, os, shutil, sys, urllib.request, zipfile

UA = {'User-Agent': 'prominence2-ru-addon port tools'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('--mrpack', required=True)
    ap.add_argument('--prism', required=True)
    ap.add_argument('--pack', default='default')
    ap.add_argument('--launcher')
    ap.add_argument('--template')
    ap.add_argument('--memory', type=int, default=10240)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    inst = os.path.join(a.prism, 'instances', a.name)
    mc = os.path.join(inst, 'minecraft')
    if os.path.exists(inst):
        raise SystemExit('exists: ' + inst)
    z = zipfile.ZipFile(a.mrpack)
    idx = json.loads(z.read('modrinth.index.json'))
    os.makedirs(mc)
    n = 0
    for name in z.namelist():
        for pre in ('overrides/', 'client-overrides/'):
            if name.startswith(pre) and not name.endswith('/'):
                p = os.path.join(mc, name[len(pre):])
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, 'wb').write(z.read(name))
                n += 1
    print('overrides', n)

    def get(f):
        p = os.path.join(mc, f['path'])
        os.makedirs(os.path.dirname(p), exist_ok=True)
        err = None
        for _ in range(3):
            try:
                b = urllib.request.urlopen(urllib.request.Request(f['downloads'][0], headers=UA), timeout=120).read()
                if hashlib.sha512(b).hexdigest() == f['hashes']['sha512']:
                    open(p, 'wb').write(b)
                    return None
                err = 'sha512 mismatch'
            except Exception as e:
                err = str(e)
        return f['path'] + ': ' + err

    files = [f for f in idx['files'] if f.get('env', {}).get('client', 'required') != 'unsupported']
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        errs = [e for e in ex.map(get, files) if e]
    print('index files', len(files), '| failed', len(errs), errs[:3])
    deps = idx['dependencies']
    comps = [{'uid': 'net.minecraft', 'version': deps['minecraft'], 'important': True},
             {'uid': 'net.fabricmc.intermediary', 'version': deps['minecraft'], 'dependencyOnly': True},
             {'uid': 'net.fabricmc.fabric-loader', 'version': deps['fabric-loader']}]
    json.dump({'components': comps, 'formatVersion': 1}, open(os.path.join(inst, 'mmc-pack.json'), 'w', encoding='utf-8'), indent=4)
    cfg = ['[General]', 'ConfigVersion=1.2', 'InstanceType=OneSix', 'iconKey=default',
           'name=Prominence II %s%s (test)' % (idx.get('versionId', '?'), ' + addon' if a.launcher else ''),
           'IgnoreJavaCompatibility=true', 'OverrideMemory=true', 'MinMemAlloc=%d' % a.memory, 'MaxMemAlloc=%d' % a.memory]
    if a.template:
        for l in open(os.path.join(a.prism, 'instances', a.template, 'instance.cfg'), encoding='utf-8').read().splitlines():
            if l.startswith(('JavaPath=', 'OverrideJavaLocation=', 'OverrideJavaArgs=', 'JvmArgs=')):
                cfg.append(l)
    if a.launcher:
        q = chr(92) + chr(34)
        cfg += ['OverrideCommands=true',
                'PreLaunchCommand="' + q + '$INST_JAVA' + q + ' -jar ' + q + '$INST_MC_DIR/prominence-addon.jar' + q
                + ('' if a.pack == 'default' else ' --pack=' + a.pack) + '"', 'PostExitCommand=', 'WrapperCommand=']
        shutil.copy2(a.launcher, os.path.join(mc, 'prominence-addon.jar'))
    open(os.path.join(inst, 'instance.cfg'), 'w', encoding='utf-8', newline='\n').write('\n'.join(cfg) + '\n')
    print('fabric loader', deps['fabric-loader'], '| instance', inst)


if __name__ == '__main__':
    main()
