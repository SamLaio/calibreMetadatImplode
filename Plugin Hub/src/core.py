"""Manifest validation and update planning; inspect single-ZIP metadata without execution."""
from calibre_plugins.plugin_hub.i18n import _ as tr
import hashlib
import json
import re
import time
from datetime import datetime
from urllib.error import HTTPError
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zipfile import ZipFile

DEFAULT_REPO = 'SamLaio/calibreMetadatImplode'
PROJECT_SOURCES = {'github:' + DEFAULT_REPO.lower(), 'gitea:https://git.samliao.idv.tw/sam/calibremetadatimplode'}
FORMAT = 'calibre-github-plugins'
IDENTITY = 'github-plugin-identity.json'
FETCH_CACHE = None
API_TOKEN = ''
MAX_JSON = 2 * 1024 * 1024
MAX_PACKAGE = 256 * 1024 * 1024


def repository(value):
    value = value.strip()
    if '://' in value and urlsplit(value).hostname != 'github.com':
        from calibre_plugins.plugin_hub import gitea
        return gitea.repository(value)
    if '://' in value:
        parsed = urlsplit(value)
        if (parsed.scheme != 'https' or parsed.hostname != 'github.com' or parsed.username
                or parsed.password or parsed.port not in (None, 443)):
            raise ValueError(tr('The source must be a GitHub HTTPS URL.'))
        parts = parsed.path.strip('/').split('/')
        if len(parts) < 2:
            raise ValueError(tr('The GitHub URL is missing a repository name.'))
        value = '/'.join(parts[:2])
    value = value.rstrip('/').removesuffix('.git')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+', value):
        raise ValueError(tr('The source must be a GitHub owner/repo.'))
    if value.split('/')[1] in ('.', '..'):
        raise ValueError(tr('Invalid GitHub repository name.'))
    return value


def source_id(repo):
    repo = repository(repo)
    return ('gitea:' if repo.startswith('https://') else 'github:') + repo.lower()


def source_url(repo):
    repo = repository(repo)
    return repo if repo.startswith('https://') else 'https://github.com/' + repo


def version(value):
    if not isinstance(value, list) or not value or len(value) > 16 or any(type(n) is not int or n < 0 for n in value):
        raise ValueError(tr('Invalid numeric plugin version.'))
    return tuple(value)


def digest(path):
    with open(path, 'rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def payload_digest(path):
    result = hashlib.sha256(b'calibre-plugin-content-v1\0')
    with ZipFile(path) as archive:
        for member in sorted(archive.infolist(), key=lambda m: m.filename):
            if member.is_dir() or member.filename == IDENTITY:
                continue
            if member.file_size > MAX_PACKAGE:
                raise ValueError(tr('The plugin file exceeds the size limit.'))
            name = member.filename.encode('utf-8')
            result.update(len(name).to_bytes(8, 'big'))
            result.update(name)
            result.update(member.file_size.to_bytes(8, 'big'))
            with archive.open(member) as stream:
                while chunk := stream.read(1024 * 1024):
                    result.update(chunk)
    return result.hexdigest()


def identity_matches(data, expected):
    return isinstance(data, dict) and all(data.get(k) == expected[k] for k in ('id', 'source'))


def identity(path):
    with ZipFile(path) as archive:
        names = archive.namelist()
        if IDENTITY not in names:
            return None
        if names.count(IDENTITY) != 1 or archive.getinfo(IDENTITY).file_size > MAX_JSON:
            raise ValueError(tr('The plugin identity file is duplicated or too large.'))
        data = json.loads(archive.read(IDENTITY))
        if not isinstance(data, dict) or not isinstance(data.get('id'), str) or not isinstance(data.get('source'), str):
            raise ValueError(tr('Invalid plugin identity file.'))
        if not re.fullmatch(r'[0-9a-f]{64}', data.get('sha256', '')):
            raise ValueError(tr('The plugin identity file is missing the content SHA-256.'))
        return data


def github_url(url):
    parsed = urlsplit(url)
    host = parsed.hostname or ''
    if (parsed.scheme != 'https' or parsed.username or parsed.password or parsed.port not in (None, 443)
            or not (host in ('github.com', 'api.github.com') or host.endswith('.githubusercontent.com'))):
        raise ValueError(tr('The download URL must use GitHub HTTPS.'))
    return url


def fetch(url, limit):
    class GitHubRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            github_url(newurl)
            redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
            if redirected is not None:
                redirected.remove_header('Authorization')
            return redirected

    github_url(url)
    api = urlsplit(url).hostname == 'api.github.com'
    cache = Path(FETCH_CACHE) if api and FETCH_CACHE is not None else None
    cached = None
    if cache is not None:
        cache = cache / hashlib.sha256(API_TOKEN.encode()).hexdigest()
        cache.mkdir(parents=True, exist_ok=True)
        cached = cache / (hashlib.sha256(url.encode()).hexdigest() + '.json')
        if cached.is_file() and 0 <= time.time_ns() - cached.stat().st_mtime_ns < 300_000_000_000:
            data = cached.read_bytes()
            if len(data) <= limit:
                return data
        cooldown = cache / 'rate-limit.json'
        try:
            until = json.loads(cooldown.read_text(encoding='utf-8'))['until']
            if isinstance(until, (int, float)) and until > time.time():
                raise ValueError(tr('GitHub API quota exhausted or temporarily rate-limited. Retry after ') + datetime.fromtimestamp(until).astimezone().strftime('%Y-%m-%d %H:%M:%S %Z') + tr('.'))
        except (OSError, KeyError, TypeError, json.JSONDecodeError):
            pass
    request = Request(url, headers={'User-Agent': 'calibre-plugin-hub/0.4.10'})
    if api and API_TOKEN:
        request.add_unredirected_header('Authorization', 'Bearer ' + validate_token(API_TOKEN))
    try:
        with build_opener(GitHubRedirect()).open(request, timeout=30) as response:
            github_url(response.url)
            data = response.read(limit + 1)
    except HTTPError as error:
        if api and error.code == 401:
            raise ValueError(tr('The GitHub token is invalid or expired. Reset or clear it in Manage sources.')) from None
        if not api or error.code not in (403, 429):
            raise
        message = error.read(MAX_JSON).decode('utf-8', errors='replace').lower()
        if error.code != 429 and error.headers.get('X-RateLimit-Remaining') != '0' and 'rate limit' not in message:
            raise
        now = time.time()
        try:
            until = max(now + 60, float(error.headers.get('X-RateLimit-Reset', 0)), now + float(error.headers.get('Retry-After', 0)))
        except ValueError:
            until = now + 60
        if cache is not None:
            cooldown.write_text(json.dumps({'until': until}), encoding='utf-8')
        raise ValueError(tr('GitHub API quota exhausted or temporarily rate-limited. Retry after ') + datetime.fromtimestamp(until).astimezone().strftime('%Y-%m-%d %H:%M:%S %Z') + tr('.') + (tr('A token is in use; authenticated quotas still apply.') if API_TOKEN else tr('Anonymous quotas are shared by the public IP address.'))) from None
    if len(data) > limit:
        raise ValueError(tr('The download exceeds the size limit.'))
    if cached is not None:
        json.loads(data)
        cached.write_bytes(data)
    return data


def validate_token(value):
    value = value.strip()
    if value and not re.fullmatch(r'[A-Za-z0-9_]{1,512}', value):
        raise ValueError(tr('Invalid token format. Paste only the token, not a URL or other text.'))
    return value


def manifest(data, repo):
    if not isinstance(data, dict) or data.get('format') != FORMAT or data.get('schema') != 1 or (not repo.startswith('https://') and data.get('source') != source_id(repo)):
        raise ValueError(tr('The update manifest format or source does not match.'))
    publisher = data.get('identity_source', data.get('source'))
    if repo.startswith('https://'):
        if isinstance(data.get('source'), str) and data['source'].startswith('gitea:') and data['source'] != source_id(repo):
            raise ValueError(tr('The update manifest format or source does not match.'))
        for declared in (data.get('source'), publisher):
            if not isinstance(declared, str) or not declared.startswith(('github:', 'gitea:')):
                raise ValueError(tr('Invalid manifest package identity source.'))
            kind, location = declared.split(':', 1)
            if source_id(location) != declared or (kind == 'gitea') != location.startswith('https://'):
                raise ValueError(tr('Invalid manifest package identity source.'))
    elif publisher != data['source']:
        raise ValueError(tr('Invalid manifest package identity source.'))
    entries = data.get('plugins')
    if not isinstance(entries, list) or len(entries) > 1000:
        raise ValueError(tr('The plugin list is invalid or too long.'))
    ids, names, assets = set(), set(), set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError(tr('Invalid plugin manifest entry.'))
        for key in ('id', 'name', 'asset', 'sha256', 'package_sha256'):
            if not isinstance(entry.get(key), str) or not entry[key]:
                raise ValueError(tr('A plugin manifest entry is missing required fields.'))
        if not re.fullmatch(r'[a-z0-9][a-z0-9._-]{0,159}', entry['id']):
            raise ValueError(tr('Invalid plugin ID.'))
        if any(c in entry['name'] for c in '/\\\x00') or len(entry['name']) > 180:
            raise ValueError(tr('Invalid plugin name.'))
        if any(not re.fullmatch(r'[0-9a-f]{64}', entry[k]) for k in ('sha256', 'package_sha256')):
            raise ValueError(tr('Invalid SHA-256 format.'))
        if '/' in entry['asset'] or '\\' in entry['asset'] or not entry['asset'].endswith('.zip'):
            raise ValueError(tr('Invalid installation asset name.'))
        version(entry.get('version'))
        version(entry.get('minimum_calibre_version'))
        platforms = entry.get('supported_platforms')
        if not isinstance(platforms, list) or not platforms or any(p not in ('windows', 'osx', 'linux') for p in platforms):
            raise ValueError(tr('Invalid supported platforms.'))
        if type(entry.get('size')) is not int or not 0 < entry['size'] <= MAX_PACKAGE:
            raise ValueError(tr('Invalid package size.'))
        if entry['id'] in ids or entry['name'] in names or entry['asset'] in assets:
            raise ValueError(tr('The update manifest contains duplicate plugins or assets.'))
        ids.add(entry['id']); names.add(entry['name']); assets.add(entry['asset'])
    return entries


def release_asset_url(repo, asset):
    if repo.startswith('https://'):
        from calibre_plugins.plugin_hub import gitea
        return gitea.asset_url(repo, asset)
    url = asset['browser_download_url']
    prefix = f'https://github.com/{repo}/releases/download/'
    if not url.lower().startswith(prefix.lower()):
        raise ValueError(tr('The asset does not belong to the specified GitHub repository.'))
    asset_id = asset.get('id')
    if type(asset_id) is int and asset_id > 0:
        url += ('&' if '?' in url else '?') + f'calibre_asset={asset_id}'
    return github_url(url)


def external_entry(repo, plugin_id, name, number, mode, release, expected):
    entry = dict(id=plugin_id, name=name, source=source_id(repo), repo=repo, version=list(number), mode=mode,
                 minimum_calibre_version=None, supported_platforms=None, sha256=None,
                 package_sha256=None, size=0, asset=expected, asset_id=None, url=None)
    try:
        if release is None:
            raise ValueError(tr('Multiple stable releases have the same plugin version; cannot select uniquely.'))
        assets = [a for a in release.get('assets', []) if a.get('name') == expected]
        if len(assets) != 1:
            raise ValueError(tr('Cannot find a unique version ZIP: ') + expected)
        asset = assets[0]
        if type(asset.get('size')) is not int or not 0 < asset['size'] <= MAX_PACKAGE:
            raise ValueError(tr('Invalid asset size.'))
        stamp = asset.get('digest')
        if stamp is not None and not re.fullmatch(r'sha256:[0-9a-f]{64}', stamp):
            raise ValueError(tr('Invalid GitHub asset digest.'))
        entry.update(size=asset['size'], url=release_asset_url(repo, asset), asset_id=asset.get('id'),
                     package_sha256=stamp[7:] if stamp else None)
    except (KeyError, ValueError) as error:
        entry['error'] = str(error)
    return entry


def single_entries(repo, rule, get=fetch):
    release = json.loads(get(f'https://api.github.com/repos/{repo}/releases/latest', MAX_JSON))
    if release.get('draft') or release.get('prerelease'):
        raise ValueError(tr('Only stable releases are accepted.'))
    match = re.fullmatch(r'v?([0-9]+(?:\.[0-9]+)+)', release.get('tag_name', ''))
    if not match:
        raise ValueError(tr('The stable release tag is not a numeric version.'))
    number = tuple(map(int, match[1].split('.')))
    return [external_entry(repo, rule['id'], rule['name'], number, 'single', release, rule['asset'].format(version='_'.join(map(str, number))))]


def prefixed_entries(repo, rules, get=fetch):
    candidates = {}
    for page in range(1, 21):
        releases = json.loads(get(f'https://api.github.com/repos/{repo}/releases?per_page=100&page={page}', 8 * MAX_JSON))
        if not isinstance(releases, list) or len(releases) > 100:
            raise ValueError(tr('Invalid GitHub releases response.'))
        for release in releases:
            if release.get('draft') or release.get('prerelease'):
                continue
            match = re.fullmatch(r'([a-z0-9_]+)-v?([0-9]+(?:\.[0-9]+)+)', release.get('tag_name', ''))
            if not match or match[1] not in rules:
                continue
            prefix, number = match[1], tuple(map(int, match[2].split('.')))
            previous = candidates.get(prefix)
            if previous is None or number > previous[0]:
                candidates[prefix] = (number, [release])
            elif number == previous[0]:
                previous[1].append(release)
        if len(releases) < 100:
            break
    else:
        raise ValueError(tr('More than 2000 releases; scan incomplete, partial results are not used.'))
    result = []
    for prefix, (number, releases) in sorted(candidates.items()):
        release = releases[0] if len(releases) == 1 else None
        result.append(external_entry(repo, repo.split('/')[0].lower() + '.' + prefix.replace('_', '-'),
                                     rules[prefix], number, 'prefixed', release,
                                     releases[0]['tag_name'] + '.zip'))
    return result


def inspect_release_zip(repo, release, get):
    import ast
    from io import BytesIO

    assets = [a for a in release['assets'] if a['name'].lower().endswith('.zip')]
    if len(assets) != 1:
        raise ValueError(tr('Expected one plugin ZIP or a plugins.json manifest.'))
    asset = assets[0]['name']
    if not re.fullmatch(r'[^/\\:]+\.zip', asset, re.I):
        raise ValueError(tr('Invalid installation asset name.'))
    plugin_id = 'single.' + hashlib.sha256(source_id(repo).encode()).hexdigest()[:24]
    entry = external_entry(repo, plugin_id, '', [0], 'single', release, asset)
    if entry.get('error'):
        raise ValueError(entry['error'])
    limit = 32 * 1024 * 1024
    if entry['size'] > limit:
        raise ValueError(tr('The plugin file exceeds the size limit.'))
    data = get(entry['url'], limit)
    fingerprint = hashlib.sha256(data).hexdigest()
    if len(data) != entry['size'] or (entry['package_sha256'] and entry['package_sha256'] != fingerprint):
        raise ValueError(tr('The download size or SHA-256 does not match the manifest.'))
    package = BytesIO(data)
    validate_zip(package)
    with ZipFile(package) as archive:
        names = [n for n in archive.namelist() if not n.endswith('/')]
        prefix = ''
        if '__init__.py' not in names:
            prefix = names[0].split('/')[0] + '/' if names else ''
            if not prefix or prefix == './' or not all(n.startswith(prefix) for n in names):
                raise ValueError(tr('Invalid installation asset name.'))
        init = archive.getinfo(prefix + '__init__.py')
        if init.file_size > MAX_JSON:
            raise ValueError(tr('The plugin file exceeds the size limit.'))
        tree = ast.parse(archive.read(init))
    plugins = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            fields = {s.targets[0].id: s.value for s in node.body
                      if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name)}
            if 'name' in fields and 'version' in fields:
                plugins.append(fields)
    if len(plugins) != 1:
        raise ValueError(tr('Cannot determine plugin name and version from ZIP.'))
    name = ast.literal_eval(plugins[0]['name'])
    number = list(ast.literal_eval(plugins[0]['version']))
    version(number)
    if not isinstance(name, str) or not name.strip() or re.search(r'[/\\:\x00]', name):
        raise ValueError(tr('Invalid plugin name.'))
    entry.update(name=name, version=number, zip_prefix=prefix, observed_asset=fingerprint)
    return [entry]


def flatten_package(package, prefix):
    from zipfile import ZIP_DEFLATED
    from shutil import copyfileobj

    normalized = package.with_name('normalized.zip')
    with ZipFile(package) as original, ZipFile(normalized, 'w', ZIP_DEFLATED) as output:
        for member in original.infolist():
            if member.is_dir():
                continue
            if not member.filename.startswith(prefix) or member.file_size > MAX_PACKAGE:
                raise ValueError(tr('Invalid installation asset name.'))
            with original.open(member) as inp, output.open(member.filename[len(prefix):], 'w') as out:
                copyfileobj(inp, out)
    validate_zip(normalized)
    return normalized


def release_entries(repo, get=None):
    repo = repository(repo)
    gitea_source = repo.startswith('https://')
    if gitea_source:
        from calibre_plugins.plugin_hub import gitea
        endpoint = gitea.api(repo) + '/releases/latest'
        if get is None:
            get = lambda url, limit: gitea.fetch(url, limit, repo)
    else:
        endpoint = f'https://api.github.com/repos/{repo}/releases/latest'
        get = get or fetch
    if repo.lower() == 'kiwidude68/calibre_plugins':
        from .prefixes import PREFIX_RULES
        return prefixed_entries(repo, PREFIX_RULES[repo.lower()], get)
    if repo.lower() in ('hamsterexastris/calibre-azw6-image-merge', 'hopkins1/tradsimpchinese'):
        from .singles import SINGLE_RULES
        return single_entries(repo, SINGLE_RULES[repo.lower()], get)
    release = json.loads(get(endpoint, MAX_JSON))
    if release.get('draft') or release.get('prerelease'):
        raise ValueError(tr('Only stable releases are accepted.'))
    assets = release.get('assets', [])
    by_name = {}
    for asset in assets:
        if asset['name'] in by_name:
            raise ValueError(tr('Duplicate release asset names.'))
        by_name[asset['name']] = asset
    if 'plugins.json' not in by_name:
        return inspect_release_zip(repo, release, get)
    data = json.loads(get(release_asset_url(repo, by_name['plugins.json']), MAX_JSON))
    entries = manifest(data, repo)
    result = []
    for entry in entries:
        # GitHub rewrites spaces in uploaded attachment names to dots.
        asset = by_name.get(entry['asset']) or by_name.get(entry['asset'].replace(' ', '.'))
        if not asset or asset.get('size') != entry['size']:
            raise ValueError(tr('The manifest and release assets do not match.'))
        row = dict(entry, mode='manifest', source=source_id(repo), repo=repo, url=release_asset_url(repo, asset))
        row.pop('rename_to', None)
        if gitea_source:
            row['identity_source'] = data.get('identity_source', data['source'])
        result.append(row)
    return result


def official_fingerprint(entry):
    # A release metadata fingerprint, never a checksum for the downloaded ZIP.
    fields = {key: entry.get(key) for key in ('id', 'version', 'last_modified', 'size', 'url')}
    return hashlib.sha256(json.dumps(fields, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def backfill_official(entries, installed, bindings):
    matches = {}
    for entry in entries:
        name = entry['name']
        binding = bindings.get(name, {})
        if identity_matches(binding, entry):
            matches.setdefault(name, []).append(entry)
    for name, choices in matches.items():
        binding = bindings[name]
        local = installed.get(name)
        if (len(choices) != 1 or not local or local.get('error') or binding.get('pending_switch')
                or binding.get('official_fingerprint') or not local.get('package_sha256')
                or local_changed(local, binding)):
            continue
        entry = choices[0]
        if (entry.get('deprecated') or entry.get('error') or local['version'] != entry['version']
                or not (binding.get('package_sha256') or binding.get('accepted_sha256') or binding.get('local_baseline'))):
            continue
        bindings[name] = dict(binding, official_fingerprint=official_fingerprint(entry))


def clear_plugin_modules(module):
    # Old and new ZIPs can share a Python package in the isolated installer.
    import sys
    import calibre_plugins
    if module.startswith('calibre_plugins.'):
        root = module.split('.')[1]
        prefix = 'calibre_plugins.' + root
        for key in tuple(sys.modules):
            if key == prefix or key.startswith(prefix + '.'):
                del sys.modules[key]
        vars(calibre_plugins).pop(root, None)


def can_rename(entry, old, installed, bindings):
    local = installed[old]
    binding = bindings.get(old, local.get('identity'))
    publisher = dict(entry, source=entry.get('identity_source', entry['source']))
    return (entry.get('mode') == 'manifest' and not entry.get('error')
            and entry['name'] not in installed and entry['name'] not in bindings
            and identity_matches(binding, entry) and not binding.get('pending_switch')
            and identity_matches(local.get('identity'), publisher)
            and sum(identity_matches(bindings.get(n, item.get('identity')), entry)
                    for n, item in installed.items()) == 1
            and local.get('version') and tuple(local['version']) < version(entry['version'])
            and not local.get('error') and old not in ('Plugin Hub', 'GitHub Plugin Updater'))


def plan(entry, installed, bindings, calibre_version, platform):
    current = installed.get(entry['name'])
    row = dict(entry, current=current['version'] if current else None, installed=current is not None, eligible=False,
               observed_sha256=current['sha256'] if current else '')
    if entry.get('error'):
        row['status'] = entry['error']
        return row
    if current is None:
        row['status'] = tr('Not installed')
        return row
    binding = bindings.get(entry['name'])
    expected = {'source': entry['source'], 'id': entry['id']}
    local_identity = current.get('identity')
    if entry.get('rename_to') and identity_matches(local_identity, dict(expected, source=entry.get('identity_source', entry['source']))):
        local_identity = expected
    if binding is None and identity_matches(local_identity, expected):
        binding = expected
    if binding is None or {k: binding.get(k) for k in expected} != expected:
        row['status'] = tr('Source binding required') if binding is None else tr('Bound to another source')
    elif (not identity_matches(local_identity, expected)
          and binding.get('accepted_sha256') != current['sha256']
          and not (binding.get('local_baseline') and binding['local_baseline'] == current.get('package_sha256'))):
        row['status'] = tr('Installed source changed; bind it again')
    elif entry.get('mode') in ('prefixed', 'single', 'calibre-official'):
        official = entry.get('mode') == 'calibre-official'
        saved_digest = current.get('package_sha256') or (binding.get('package_sha256') if binding.get('accepted_sha256') == current['sha256'] else None)
        if (entry.get('zip_prefix') and saved_digest == binding.get('package_sha256')
                and binding.get('upstream_sha256') == entry.get('observed_asset')):
            row['status'] = tr('Identical content')
        elif saved_digest and saved_digest == entry.get('package_sha256'):
            row['status'] = tr('Identical asset')
        elif current['version'] is None:
            row['status'] = tr('The installed plugin failed to load; select it to repair')
        elif tuple(current['version']) < version(entry['version']):
            row['status'], row['eligible'] = tr('Update available'), True
        elif tuple(current['version']) == version(entry['version']):
            if official:
                previous = binding.get('official_fingerprint')
                if not previous:
                    row['status'] = tr('Same version (no official index baseline)')
                elif previous == official_fingerprint(entry):
                    row['status'] = tr('Up to date')
                else:
                    row['status'] = tr('Official release information changed')
            elif binding.get('asset_id') and entry.get('asset_id') and binding['asset_id'] != entry['asset_id']:
                row['status'] = tr('Same version (asset replaced; content not verified)')
            else:
                row['status'] = tr('Same version (asset changed or no checksum baseline)')
        else:
            row['status'] = tr('Remote version is older (select to downgrade)')
        if not official and not entry.get('package_sha256'):
            row['status'] += tr('; source provides no asset SHA')
    elif current['sha256'] == entry['sha256'] and not binding.get('local_baseline'):
        row['status'] = tr('Identical content')
    elif current['version'] is None:
        row['status'] = tr('The installed plugin failed to load; cannot compare versions')
    elif tuple(calibre_version) < version(entry['minimum_calibre_version']) or platform not in entry['supported_platforms']:
        row['status'] = tr('Incompatible with this calibre version or platform')
    elif version(entry['version']) < tuple(current['version']):
        row['status'] = tr('Remote version is older (select to downgrade)')
    elif version(entry['version']) == tuple(current['version']):
        row['status'] = tr('Same version, different content (select to reinstall)')
    else:
        row['status'] = tr('Update available')
        row['eligible'] = True
    return row


def installed_plugins(bindings=None):
    from calibre.customize import PluginInstallationType
    from calibre.customize.ui import config, initialized_plugins, plugin_dir
    loaded = {p.name: p for p in initialized_plugins() if p.installation_type == PluginInstallationType.EXTERNAL}
    result = {}
    for name, original in config['plugins'].items():
        path = Path(plugin_dir) / (name + '.zip')
        if not path.is_file():
            path = Path(original)
        package_sha = None
        try:
            package_sha = digest(path)
            stamp = identity(path)
            binding = (bindings or {}).get(name, {})
            verify_content = binding.get('accepted_sha256') and not binding.get('package_sha256')
            result[name] = {'path': str(path), 'package_sha256': package_sha, 'version': list(loaded[name].version) if name in loaded else None,
                            'sha256': stamp['sha256'] if stamp and not verify_content else payload_digest(path), 'identity': stamp}
        except Exception as error:
            result[name] = {'path': str(path), 'version': None, 'package_sha256': package_sha, 'sha256': '', 'identity': None, 'error': str(error)}
    return result


def local_changed(local, binding):
    if not local.get('package_sha256'):
        return False
    if binding.get('local_baseline') or binding.get('package_sha256'):
        return (binding.get('local_baseline') or binding['package_sha256']) != local['package_sha256']
    return bool(binding.get('accepted_sha256') and binding['accepted_sha256'] != local['sha256'])


def inventory(installed, bindings, catalog, complete):
    rows = []
    for name, local in installed.items():
        binding = bindings.get(name, {})
        choices = [e for e in catalog if e['name'] == name]
        tracked = [e for e in choices if identity_matches(binding, e)]
        official = [e for e in choices if e['source'] == 'calibre:official']
        origin = binding.get('installed_from', {}).get('source')
        confirmed = origin if local.get('package_sha256') and local['package_sha256'] == binding.get('package_sha256') else None
        warning = local_changed(local, binding)
        symbol = ('!' if warning else '?' if len(official) > 1 else
                  ('✓' if confirmed == 'calibre:official' else '○' if confirmed and confirmed != 'local:file' else '△') if official
                  else '✕' if complete else '?')
        row = dict(name=name, current=local['version'], installed=True, version=[], eligible=False,
                   source=binding.get('source', ''), id=binding.get('id', ''), repo=binding.get('source', ''),
                   status=tr('Source unavailable') if binding.get('source') else tr('Source binding required'))
        if len(tracked) == 1:
            row.update(tracked[0])
        elif not tracked:
            origin_id = bindings.get(name, local.get('identity'))
            matches = [e for e in catalog if identity_matches(origin_id, e)]
            if len(matches) == 1 and matches[0]['name'] != name:
                renamed = matches[0]
                row.update(version=renamed['version'], status=renamed.get('error') or
                           tr('Renamed to {name}. Back up settings and follow the manual upgrade instructions.').format(name=renamed['name']))
                if can_rename(renamed, name, installed, bindings):
                    row.update(renamed)
                    row.update(name=name, rename_to=renamed['name'], current=local['version'], installed=True,
                               observed_sha256=local['sha256'], observed_package=local['package_sha256'],
                               observed_binding=binding, eligible=True,
                               status=tr('Update and rename to {name}').format(name=renamed['name']))
        if not official and complete and binding.get('source') == 'calibre:official':
            row.update(status=tr('No longer listed'), eligible=False)
        if warning or local.get('error'):
            row.update(eligible=False, status=local.get('error') or tr('Local SHA-256 changed'))
        if not warning and not local.get('error') and binding.get('pending_switch') and tracked:
            row.update(eligible=False, status=tr('Update selected to install from the tracked source'))
        # A manual update may replace the local copy, but only from the tracked source.
        row['manual_replace'] = bool(len(tracked) == 1 and row.get('url') and not row['eligible']
                                     and not row.get('error') and not local.get('error') and local['version'])
        row['reinstallable'] = row['manual_replace'] and row['version'] == local['version']
        # A matching ZIP identifies the package, not how it was installed.
        package = local.get('package_sha256')
        row['project_match'] = bool(not origin and not warning and not local.get('error') and package and any(
            e['source'] in PROJECT_SOURCES and e.get('package_sha256') == package for e in choices))
        row.update(local_package=local.get('package_sha256'), symbol=symbol, origin=origin or '', warning=warning,
                   official_version=official[0]['version'] if len(official) == 1 else [])
        rows.append(row)
    return rows


def check(sources, bindings, official=False, refresh=True):
    from calibre.customize.ui import BLACKLISTED_PLUGINS, initialized_plugins
    installed = installed_plugins(bindings)
    reserved = {p.name for p in initialized_plugins()} - set(installed)
    catalog, errors = [], []
    complete = False
    if official:
        from calibre_plugins.plugin_hub import calibre_official
        try:
            entries, issues = calibre_official.directory(BLACKLISTED_PLUGINS, FETCH_CACHE, refresh)
            complete = not issues
            errors.extend(issues)
            backfill_official(entries, installed, bindings)
            catalog.extend(entries)
        except Exception as error:
            errors.append(f'calibre: {error}')
    for repo in sources:
        try:
            catalog.extend(release_entries(repo))
        except Exception as error:
            errors.append(f'{repo}：{error}')
    return evaluate_catalog([e for e in catalog if e['name'] not in reserved], installed, bindings, complete, errors)


def evaluate_catalog(catalog, installed, bindings, complete, errors):
    from calibre.constants import numeric_version, iswindows, ismacos
    from calibre.customize.ui import BLACKLISTED_PLUGINS
    platform = 'windows' if iswindows else 'osx' if ismacos else 'linux'
    candidates = []
    for entry in catalog:
        name = entry['name']
        if name in BLACKLISTED_PLUGINS:
            continue
        local = installed.get(name, {})
        row = plan(entry, installed, bindings, numeric_version, platform)
        row['source_error'] = entry.get('error')
        row.update(observed_package=local.get('package_sha256'), observed_binding=bindings.get(name, {}))
        if local.get('error'):
            row['error'] = local['error']
        elif entry.get('deprecated'):
            row['error'] = tr('Deprecated')
        elif set(entry.get('uninstall_names', ())).intersection(installed) - {name}:
            row['error'] = tr('Remove old plugins manually after backup')
        elif entry.get('minimum_calibre_version') and (
                tuple(numeric_version) < version(entry['minimum_calibre_version'])
                or platform not in entry['supported_platforms']):
            row['error'] = tr('Incompatible with this calibre version or platform')
        if row.get('error'):
            row.update(status=row['error'], eligible=False)
        candidates.append(row)
    return {'rows': inventory(installed, bindings, candidates, complete), 'errors': errors,
            'catalog': candidates, 'complete': complete}


def validate_zip(package):
    with ZipFile(package) as archive:
        members = archive.infolist()
        if len(members) > 10000 or sum(m.file_size for m in members) > 1024 * 1024 * 1024:
            raise ValueError(tr('The package exceeds the unpacked size or file count limit.'))
        if len({m.filename for m in members}) != len(members) or any(
                m.filename.startswith('/') or '\\' in m.filename or ':' in m.filename
                or '..' in m.filename.split('/') for m in members):
            raise ValueError(tr('The package contains duplicate or unsafe paths.'))


def install_files(files, bindings, backup_root, auto_backup=True):
    import tempfile
    from calibre.customize.ui import load_plugin
    result = {'installed': [], 'failed': [], 'backups': [], 'installed_state': {}}
    seen = set()
    for path in map(Path, files):
        try:
            with path.open('rb') as stream:
                data = stream.read(MAX_PACKAGE + 1)
            if len(data) > MAX_PACKAGE:
                raise ValueError(tr('The plugin file exceeds the size limit.'))
            with tempfile.TemporaryDirectory() as folder:
                package = Path(folder) / 'incoming.zip'
                package.write_bytes(data)
                validate_zip(package)
                cls = load_plugin(str(package))
                name, number = cls.name, list(cls.version)
            version(number)
            if name.casefold() in seen:
                raise ValueError(tr('Duplicate source'))
            seen.add(name.casefold())
            current = installed_plugins(bindings).get(name)
            entry = dict(name=name, version=number, mode='local-file', source='local:file', id=name,
                         url='', size=len(data), package_sha256=hashlib.sha256(data).hexdigest(),
                         fresh=current is None, replace=True, observed_sha256=current['sha256'] if current else '',
                         observed_package=current.get('package_sha256') if current else None)
            outcome = install([entry], bindings, backup_root, get=lambda *args: data, force=True, auto_backup=auto_backup)
            for key in ('installed', 'failed', 'backups'):
                result[key].extend(outcome[key])
            result['installed_state'].update(outcome['installed_state'])
        except Exception as error:
            result['failed'].append(f'{path.name}：{error}')
    return result


def install(entries, bindings, backup_root, get=fetch, force=False, auto_backup=True):
    from .updater_settings import Settings
    import shutil
    import tempfile
    from datetime import datetime
    from uuid import uuid4
    from calibre.constants import numeric_version, iswindows, ismacos
    from calibre.customize.ui import (BLACKLISTED_PLUGINS, add_plugin, config, disable_plugin,
                                     enable_plugin, is_disabled, load_plugin, plugin_dir)
    installed, result = installed_plugins(bindings), {'installed': [], 'failed': [], 'backups': [], 'installed_state': {}}
    platform = 'windows' if iswindows else 'osx' if ismacos else 'linux'
    for entry in entries:
        name = entry['name']
        target_name = entry.get('rename_to', name)
        renaming = target_name != name
        try:
            if renaming:
                from calibre.customize.ui import initialized_plugins, remove_plugin
                old_path = Path(plugin_dir) / (name + '.zip')
                target = Path(plugin_dir) / (target_name + '.zip')
                if (not target_name.strip(' .') or re.search(r'[\\/:*?"<>|\x00-\x1f]', target_name)
                        or name not in installed or old_path.parent != Path(plugin_dir) or old_path.is_symlink()
                        or Path(installed[name]['path']) != old_path or not old_path.is_file()
                        or target.exists() or target.is_symlink() or target_name in BLACKLISTED_PLUGINS
                        or any(p.name.casefold() == target_name.casefold() for p in initialized_plugins())
                        or not can_rename(dict(entry, name=target_name), name, installed, bindings)
                        or entry.get('fresh') or entry.get('replace')
                        or sum(e.get('rename_to', e['name']).casefold() == target_name.casefold() for e in entries) != 1):
                    raise ValueError(tr('Installed content changed since checking; check again.'))
            official = entry.get('mode') == 'calibre-official'
            external = official or entry.get('mode') in ('prefixed', 'single', 'local-file')
            if (not name.strip(' .') or re.search(r'[\\/:*?"<>|\x00-\x1f]', name)
                    or sum(e['name'] == name for e in entries) != 1 or entry.get('deprecated')
                    or set(entry.get('uninstall_names', ())).intersection(installed) - {name}):
                raise ValueError(tr('Invalid installation asset name.'))
            if entry.get('error'):
                raise ValueError(entry['error'])
            current = installed.get(name)
            fresh = entry.get('fresh', False)
            if fresh:
                from calibre.customize.ui import initialized_plugins
                if (current or any(p.name.casefold() == name.casefold() for p in initialized_plugins())
                        or (Path(plugin_dir) / (name + '.zip')).exists()):
                    raise ValueError(tr('Installed content changed since checking; check again.'))
                current = {'version': None, 'sha256': ''}
            binding = bindings.get(name, {})
            needs_confirmation = (local_changed(current, binding) or binding.get('pending_switch')
                                  or (binding and not identity_matches(binding, entry))) if current else False
            if (not current or current['sha256'] != entry['observed_sha256']
                    or entry.get('observed_binding', binding) != binding
                    or entry.get('observed_package', current.get('package_sha256')) != current.get('package_sha256')
                    or (not fresh and needs_confirmation
                        and not entry.get('replace'))):
                raise ValueError(tr('Installed content changed since checking; check again.'))
            if (not fresh and not force and not entry.get('manual_replace') and not binding.get('local_baseline') and not binding.get('package_sha256')
                    and payload_digest(current['path']) != current['sha256']):
                raise ValueError(tr('Installed content does not match its identity SHA. Resolve local changes first.'))
            incompatible = (official or not external) and (tuple(numeric_version) < version(entry['minimum_calibre_version'])
                                             or platform not in entry['supported_platforms'])
            manual = (entry.get('manual_replace') and entry.get('replace')
                      and not fresh and identity_matches(binding, entry)
                      and entry.get('local_package') == current.get('package_sha256'))
            if (name in BLACKLISTED_PLUGINS or incompatible
                    or (not force and not manual and not plan(entry, installed, bindings, numeric_version, platform)['eligible'])):
                raise ValueError(tr('The plugin is incompatible, blocked by calibre, or not eligible for a normal update.'))
            if official and get is fetch:
                from calibre_plugins.plugin_hub import calibre_official
                data = calibre_official.download(entry['asset'], MAX_PACKAGE)
            elif get is fetch and entry['repo'].startswith('https://'):
                from calibre_plugins.plugin_hub import gitea
                data = gitea.fetch(entry['url'], MAX_PACKAGE, entry['repo'])
            else:
                data = get(entry['url'], MAX_PACKAGE)
            package_sha = hashlib.sha256(data).hexdigest()
            if (((not official or entry.get('size') is not None) and len(data) != entry['size'])
                    or (entry.get('package_sha256') and package_sha != entry['package_sha256'])):
                raise ValueError(tr('The download size or SHA-256 does not match the manifest.'))
            with tempfile.TemporaryDirectory(prefix='github-plugin-update-') as temporary:
                package = Path(temporary) / 'incoming.zip'
                package.write_bytes(data)
                validate_zip(package)
                if entry.get('observed_asset') and package_sha != entry['observed_asset']:
                    raise ValueError(tr('File checksum mismatch after installation.'))
                if entry.get('zip_prefix') and external:
                    package = flatten_package(package, entry['zip_prefix'])
                    package_sha = digest(package)
                content_sha = payload_digest(package)
                if not external:
                    stamp = identity(package)
                    if (not identity_matches(stamp, dict(entry, source=entry.get('identity_source', entry['source']))) or stamp['sha256'] != entry['sha256']
                            or content_sha != entry['sha256']):
                        raise ValueError(tr('Package identity does not match the update manifest.'))
                # Keep temporary rollback material even when retained backups are disabled.
                backup = (Path(backup_root) / (datetime.now().strftime('%Y%m%d-%H%M%S-') + uuid4().hex[:12])
                          if auto_backup and not fresh else Path(temporary) / 'recovery')
                backup.mkdir(mode=0o700, parents=True)
                safe_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', name).strip(' .')[:100] or 'plugin'
                old_version = '.'.join(map(str, current['version'])) if current['version'] else tr('Unknown version')
                previous = backup / f'{safe_name}-{old_version}.zip'
                if not fresh:
                    shutil.copyfile(current['path'], previous)
                    if digest(previous) != current['package_sha256']:
                        raise ValueError(tr('Installed content changed since checking; check again.'))
                registry = dict(config['plugins'])
                disabled, enabled = set(config['disabled_plugins']), set(config['enabled_plugins'])
                customization = dict(config['plugin_customization'])
                state = {'name': name, 'version': current['version'], 'sha256': current['sha256'], 'package': previous.name,
                         'plugins': registry, 'disabled_plugins': sorted(disabled),
                         'enabled_plugins': sorted(enabled), 'plugin_customization': customization}
                settings = Settings(plugin_dir, backup, name, target_name)
                if auto_backup and not fresh:
                    state['binding'] = binding
                    (backup / 'state.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
                    result['backups'].append(str(backup))
                target = Path(plugin_dir) / (target_name + '.zip')
                had_target = target.is_file()
                if renaming:
                    module = next(type(p).__module__ for p in initialized_plugins() if p.name == name)
                    clear_plugin_modules(module)
                old_binding = bindings.get(name)
                changed = False
                try:
                    settings.migrate()
                    try:
                        cls = load_plugin(str(package))
                    except Exception as error:
                        raise ValueError(tr('Cannot load plugin: ') + str(error)) from error
                    if cls.name != target_name or tuple(cls.version) != version(entry['version']):
                        raise ValueError(tr('The declared plugin name or version does not match the manifest.'))
                    # The official index can supply defaults different from calibre's inherited ones.
                    # Its constraints were checked before download. Only manifests promise exact declarations.
                    if not external and (tuple(cls.minimum_calibre_version) != version(entry['minimum_calibre_version'])
                                         or set(cls.supported_platforms) != set(entry['supported_platforms'])):
                        raise ValueError(tr('The declared compatibility does not match the manifest.'))
                    if tuple(numeric_version) < tuple(cls.minimum_calibre_version) or platform not in cls.supported_platforms:
                        raise ValueError(tr('The plugin is incompatible with this calibre version or platform.'))
                    was_disabled = is_disabled(name)
                    if renaming and (had_target or target.is_symlink() or target.exists() or old_path.is_symlink()
                                     or digest(previous) != digest(old_path) or payload_digest(previous) != current['sha256']):
                        raise ValueError(tr('Installed content changed since checking; check again.'))
                    changed = True
                    if renaming:
                        remove_plugin(name)
                        if name in config['plugins'] or old_path.exists():
                            raise ValueError(tr('Installed content changed since checking; check again.'))
                    add_plugin(str(package))
                    (disable_plugin if was_disabled else enable_plugin)(target_name)
                    if target_name not in config['plugins'] or digest(target) != package_sha:
                        raise ValueError(tr('File checksum mismatch after installation.'))
                    record = {'id': entry['id'], 'source': entry['source'], 'accepted_sha256': content_sha,
                              'package_sha256': package_sha,
                              'installed_from': {k: entry[k] for k in ('id', 'source', 'version')},
                              'digest_origin': ('manifest' if not external else
                                                'asset' if entry.get('package_sha256') else 'local')}
                    if official:
                        record['official_fingerprint'] = official_fingerprint(entry)
                    if external:
                        record['asset_id'] = entry.get('asset_id')
                        record['upstream_sha256'] = entry.get('observed_asset') or entry.get('package_sha256')
                    if entry.get('mode') == 'local-file':
                        record = dict(installed_from=record['installed_from'], accepted_sha256=content_sha,
                                      package_sha256=package_sha, digest_origin='local')
                        if binding.get('source'):
                            record.update(source=binding['source'], id=binding['id'], pending_switch=True)
                    if renaming:
                        if name in customization:
                            updated = dict(customization)
                            updated[target_name] = updated.pop(name)
                            config['plugin_customization'] = updated
                        bindings.pop(name, None)
                    if hasattr(bindings, 'save'):
                        bindings.save(target_name, record)
                    bindings[target_name] = record
                except Exception:
                    if changed:
                        if renaming:
                            if old_binding is not None:
                                bindings[name] = old_binding
                            shutil.copyfile(previous, old_path)
                        if had_target:
                            shutil.copyfile(previous, target)
                        else:
                            target.unlink(missing_ok=True)
                        config['plugins'] = registry
                        config['disabled_plugins'] = disabled
                        config['enabled_plugins'] = enabled
                        config['plugin_customization'] = customization
                    settings.restore()
                    if renaming:
                        from calibre.customize.ui import initialize_plugins
                        clear_plugin_modules(module)
                        initialize_plugins()
                    raise
                result['installed_state'][target_name] = {'sha256': content_sha, 'version': entry['version']}
                result['installed'].append(target_name)
        except Exception as error:
            result['failed'].append(f'{name}：{error}')
    return result


def backup_directory(prefs, config_root):
    path = Path(prefs.get('backup_dir') or Path(config_root) / 'plugin-hub-backups').expanduser()
    if not path.is_absolute():
        raise ValueError(tr('The backup folder must be an absolute path.'))
    return path


def remove_selected(entries, prefs, backup_root):
    import shutil
    import tempfile
    from calibre.customize.ui import config, plugin_dir, remove_plugin
    from .updater_settings import Settings

    result = {'removed': [], 'failed': [], 'backups': []}
    for entry in entries:
        name = entry['name']
        try:
            target = Path(plugin_dir) / (name + '.zip')
            if (name == 'Plugin Hub' or name not in config['plugins'] or target.parent != Path(plugin_dir)
                    or not target.is_file() or target.is_symlink()
                    or digest(target) != entry.get('local_package')):
                raise ValueError(tr('Installed content changed since checking; check again.'))
            bindings = dict(prefs.get('bindings', {}))
            binding = bindings.pop(name, None)
            with tempfile.TemporaryDirectory(prefix='plugin-remove-') as temp:
                folder = Path(temp)
                if backup_root is not None:
                    backup_root.mkdir(parents=True, exist_ok=True)
                    folder = Path(tempfile.mkdtemp(prefix='remove-', dir=backup_root))
                previous = folder / target.name
                shutil.copyfile(target, previous)
                if digest(previous) != entry['local_package']:
                    raise ValueError(tr('File checksum mismatch after installation.'))
                settings = Settings(plugin_dir, folder, name, name)
                registry = {k: config[k].copy() for k in ('plugins', 'plugin_customization', 'disabled_plugins', 'enabled_plugins')}
                if backup_root is not None:
                    state = dict(name=name, package=previous.name, package_sha256=entry['local_package'],
                                 binding=binding, customization=config['plugin_customization'].get(name),
                                 disabled=name in config['disabled_plugins'], enabled=name in config['enabled_plugins'])
                    (folder / 'state.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
                    result['backups'].append(str(folder))
                try:
                    remove_plugin(name)
                    if name in config['plugins'] or target.exists():
                        raise ValueError(tr('Removal incomplete'))
                    prefs['bindings'] = bindings
                except Exception:
                    shutil.copyfile(previous, target)
                    for field, value in registry.items():
                        config[field] = value
                    settings.restore()
                    raise
                result['removed'].append(name)
        except Exception as error:
            result['failed'].append(f'{name}：{error}')
    return result


def worker():
    global FETCH_CACHE, API_TOKEN
    import sys
    import traceback
    from calibre.utils.config import JSONConfig, config_dir
    job_path, report_path = map(Path, sys.argv[-2:])
    try:
        FETCH_CACHE = Path(config_dir) / 'plugin-hub-cache'
        job = json.loads(job_path.read_text(encoding='utf-8'))
        prefs = JSONConfig('plugins/plugin_hub')
        API_TOKEN = validate_token(prefs.get('github_token', ''))
        from calibre_plugins.plugin_hub import gitea
        gitea.TOKENS = {host: validate_token(token) for host, token in prefs.get('gitea_tokens', {}).items()}
        class Bindings(dict):
            def save(self, name, record):
                prefs['bindings'] = {**self, name: record}

        bindings = Bindings(prefs.get('bindings', {}))
        if job['mode'] == 'check':
            result = check(job['sources'], bindings, job.get('official', False), job.get('refresh', True))
            if bindings != prefs.get('bindings', {}):
                prefs['bindings'] = dict(bindings)
        elif job['mode'] in ('remove', 'files', 'install'):
            # Older dialogs can force the whole batch on for a single reinstall.
            auto_backup = (prefs.get('auto_backup', True) is True
                           and job.get('auto_backup', True) is True)
            backup_root = backup_directory(prefs, config_dir) if auto_backup else None
            if job['mode'] == 'remove':
                result = remove_selected(job['entries'], prefs, backup_root)
            elif job['mode'] == 'files':
                result = install_files(job['files'], bindings, backup_root, auto_backup=auto_backup)
            else:
                result = install(job['entries'], bindings, backup_root,
                                 force=job.get('force') is True, auto_backup=auto_backup)
        else:
            raise ValueError(tr('Unknown job mode.'))
        if result.get('installed') or result.get('removed'):
            # calibre's running GUI still holds the modules loaded at startup.
            local = installed_plugins(bindings)
            for name, state in result.get('installed_state', {}).items():
                if name in local:
                    local[name]['version'] = state['version']
            result['local'] = local
    except Exception as error:
        result = {'error': str(error), 'details': traceback.format_exc()}
    report_path.write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')
