"""Read calibre's plugin directory without loading any plugin code."""
import bz2
import json
import re
import time

from calibre_plugins.plugin_hub.i18n import _ as tr
from calibre_plugins.plugin_hub.core import MAX_JSON, MAX_PACKAGE, version

BASE = 'https://code.calibre-ebook.com/plugins/'
SOURCE = 'calibre:official'


def download(filename, limit):
    from calibre.utils.https import get_https_resource_securely
    if filename != 'plugins.json.bz2' and not re.fullmatch(r'[0-9]+(?:-deprecated)?\.zip', filename):
        raise ValueError(tr('Invalid calibre plugin filename'))
    with get_https_resource_securely(BASE + filename, timeout=25, max_redirects=0, get_response=True) as response:
        if response.status != 200:
            raise ValueError(f'HTTP {response.status}')
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(tr('Download too large'))
    return data


def parse(data, blocked):
    if len(data) > MAX_JSON:
        raise ValueError(tr('Index too large'))
    decoder = bz2.BZ2Decompressor()
    raw = decoder.decompress(data, max_length=8 * MAX_JSON)
    if not decoder.eof or decoder.unused_data:
        raise ValueError(tr('Invalid or oversized BZip2 index'))
    index = json.loads(raw)
    if not isinstance(index, dict) or not 0 < len(index) <= 5000:
        raise ValueError(tr('Invalid calibre index'))
    entries, errors = [], []
    for key, item in index.items():
        try:
            name = item.get('name') or item['index_name']
            if name in blocked:
                continue
            asset = item['file']
            size = item.get('size')
            platforms = item['supported_platforms']
            old = item.get('uninstall') or []
            if (not isinstance(name, str) or not name.strip(' .') or re.search(r'[\\/:*\x00-\x1f?"<>|]', name)
                    or not re.fullmatch(r'[0-9]+(?:-deprecated)?\.zip', asset)
                    or (size is not None and (type(size) is not int or not 0 < size <= MAX_PACKAGE))
                    or not isinstance(platforms, list) or not platforms
                    or not set(platforms) <= {'windows', 'osx', 'linux'}
                    or not isinstance(old, list) or not all(isinstance(x, str) for x in old)
                    or type(item.get('deprecated', False)) is not bool):
                raise ValueError(tr('Invalid metadata'))
            version(item['version'])
            version(item['minimum_calibre_version'])
            entry = {k: str(item.get(k) or '') for k in (
                'author', 'description', 'category', 'last_modified', 'thread_url', 'donate', 'index_name')}
            entries.append(dict(entry, name=name, id=SOURCE + ':' + asset.split('.')[0].removesuffix('-deprecated'), source=SOURCE,
                                mode='calibre-official', repo='calibre', asset=asset, url=BASE + asset,
                                version=item['version'], minimum_calibre_version=item['minimum_calibre_version'],
                                supported_platforms=platforms, uninstall_names=old, deprecated=item.get('deprecated', False),
                                size=size, sha256=None, package_sha256=None))
        except (AttributeError, TypeError, KeyError, ValueError) as error:
            errors.append(f'{key}: {error}')
    return entries, errors


def directory(blocked, cache, refresh):
    path = cache / 'official.json.bz2' if cache else None
    if path and not refresh:
        try:
            if 0 <= time.time() - path.stat().st_mtime < 86400:
                with path.open('rb') as stream:
                    return parse(stream.read(MAX_JSON + 1), blocked)
        except (OSError, ValueError):
            pass
    data = download('plugins.json.bz2', MAX_JSON)
    entries, errors = parse(data, blocked)
    if path and not errors:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix('.tmp')
            temp.write_bytes(data)
            temp.replace(path)
        except OSError:
            pass
    return entries, errors
