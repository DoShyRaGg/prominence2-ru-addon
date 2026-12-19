# upload.py: sends the checked edition jar of a GitHub release to CurseForge (Upload API). Run by the
# Edition CurseForge workflow after the hash and base checks; never with a local build.
#   python upload.py <prominence-ru-<version>.jar> --changelog <file> [--dry-run]
#   python upload.py --update-file <file id> --changelog <file> [--dry-run]: only the changelog of a file already on
#     CurseForge (Project File Management API, update-file); nothing is uploaded.
# env: CURSEFORGE_TOKEN (repository secret; never printed), CURSEFORGE_PROJECT_ID (repository variable).
# --dry-run: checks the token and resolves the game version ids, prints the metadata, uploads nothing.
# The file's settings follow page/README.md: Release, Minecraft 1.20.1, Fabric, Client, Java 17, Fabric API required.
import json, os, re, sys, urllib.error, urllib.request, uuid

API = 'https://minecraft.curseforge.com/api'
UA = 'prominence2-ru-addon-ci'
# (version name, hint: slug prefix of its version type, used only when the name alone is ambiguous)
WANT = [('1.20.1', 'minecraft-1-20'), ('Fabric', 'modloader'), ('Client', 'environment'), ('Java 17', 'java')]
RELATIONS = {'projects': [{'slug': 'fabric-api', 'type': 'requiredDependency'}]}


def call(path, token, data=None, ctype=None):
    req = urllib.request.Request(API + path, data=data, headers={'X-Api-Token': token, 'User-Agent': UA})
    if ctype:
        req.add_header('Content-Type', ctype)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:  # the body says why (errorCode/errorMessage); the request headers are not printed
        sys.exit(f'CurseForge {path}: HTTP {e.code}: {e.read().decode("utf-8", "replace")[:1000]}')


def vtype(v):  # the API spells it gameVersionTypeID
    return v.get('gameVersionTypeID', v.get('gameVersionTypeId'))


def game_versions(token):
    types = {t['id']: t.get('slug', '') for t in call('/game/version-types', token)}
    versions = call('/game/versions', token)
    ids, errors = [], []
    for name, hint in WANT:
        found = [v for v in versions if v.get('name') == name]
        if len(found) > 1:
            found = [v for v in found if types.get(vtype(v), '').startswith(hint)]
        if len(found) != 1:
            near = sorted({f"{v.get('name')} ({types.get(vtype(v), '?')})" for v in versions
                           if name.split()[0].lower() in str(v.get('name', '')).lower()})[:20]
            errors.append(f'game version "{name}": {len(found)} matches; similar: {", ".join(near) or "none"}')
        else:
            ids.append(found[0]['id'])
            print(f'game version {name} -> {found[0]["id"]} ({types.get(vtype(found[0]), "?")})')
    if errors:
        sys.exit('\n'.join(errors))
    return ids


def main():
    args = sys.argv[1:]
    dry = '--dry-run' in args
    changelog = open(args[args.index('--changelog') + 1], encoding='utf-8').read().strip()
    update = args[args.index('--update-file') + 1] if '--update-file' in args else None
    if update is None:
        jar = next(a for a in args if a.endswith('.jar'))
        m = re.fullmatch(r'prominence-ru-(.+)\.jar', os.path.basename(jar))
        if not m:
            sys.exit(f'{jar}: not a prominence-ru-<version>.jar')
    elif not update.isdigit():
        sys.exit(f'--update-file {update}: not a file id')
    token = os.environ.get('CURSEFORGE_TOKEN', '')
    if not token:
        sys.exit('CURSEFORGE_TOKEN is not set (repository secret)')
    project = os.environ.get('CURSEFORGE_PROJECT_ID', '').strip()
    if not project.isdigit():
        if dry:
            print('note: CURSEFORGE_PROJECT_ID (repository variable) is not set yet; a real upload would stop here')
        else:
            sys.exit('CURSEFORGE_PROJECT_ID (repository variable) is not set: add the project id first')
    if update:
        metadata = {'fileID': int(update), 'changelog': changelog, 'changelogType': 'markdown'}
        print('update-file:', json.dumps(dict(metadata, changelog=f'<{len(changelog)} characters>')))
        if dry:
            print('dry run: nothing changed')
            return
        boundary = uuid.uuid4().hex
        body = (f'--{boundary}\r\nContent-Disposition: form-data; name="metadata"\r\n'
                f'Content-Type: application/json\r\n\r\n').encode() + json.dumps(metadata).encode('utf-8') + \
            f'\r\n--{boundary}--\r\n'.encode()
        r = call(f'/projects/{project}/update-file', token, body, f'multipart/form-data; boundary={boundary}')
        print(f'changelog of file {r.get("id", update)} in project {project} updated')
        return
    metadata = {'changelog': changelog, 'changelogType': 'markdown', 'displayName': f'prominence-ru {m.group(1)}',
                'gameVersions': game_versions(token), 'releaseType': 'release', 'relations': RELATIONS}
    shown = dict(metadata, changelog=f'<{len(changelog)} characters>')
    print('metadata:', json.dumps(shown, ensure_ascii=False))
    if dry:
        print('dry run: token works, versions resolved, nothing uploaded')
        return
    boundary = uuid.uuid4().hex
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="metadata"\r\n'
            f'Content-Type: application/json\r\n\r\n').encode() + json.dumps(metadata).encode('utf-8') + \
        (f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{os.path.basename(jar)}"\r\n'
         f'Content-Type: application/java-archive\r\n\r\n').encode() + open(jar, 'rb').read() + \
        f'\r\n--{boundary}--\r\n'.encode()
    r = call(f'/projects/{project}/upload-file', token, body, f'multipart/form-data; boundary={boundary}')
    print(f'uploaded {os.path.basename(jar)} to project {project}: file id {r.get("id")}')


if __name__ == '__main__':
    main()
