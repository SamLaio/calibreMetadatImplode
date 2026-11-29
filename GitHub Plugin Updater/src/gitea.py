"""Gitea HTTPS transport. Tokens never cross an origin or follow redirects."""
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit, unquote
from urllib.request import HTTPRedirectHandler, Request, build_opener
from calibre_plugins.github_plugin_updater.i18n import _ as tr

TOKENS = {}


def repository(value):
    parsed = urlsplit(value.strip())
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password
            or parsed.port not in (None, 443) or parsed.query or parsed.fragment
            or parsed.hostname in ('github.com', 'api.github.com')
            or parsed.hostname.endswith('.githubusercontent.com')):
        raise ValueError(tr('A Gitea source must be an HTTPS repository URL.'))
    parts = parsed.path.strip('/').split('/')
    if len(parts) < 2:
        raise ValueError(tr('The repository URL is missing an owner or repository.'))
    owner, name = parts[0], parts[1].removesuffix('.git')
    if (not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', owner)
            or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', name)):
        raise ValueError(tr('Invalid repository owner or name.'))
    return 'https://' + parsed.hostname.lower() + '/' + owner + '/' + name


def origin(repo):
    parsed = urlsplit(repository(repo))
    return 'https://' + parsed.hostname


def api(repo):
    return origin(repo) + '/api/v1/repos' + urlsplit(repository(repo)).path


def checked_url(url, repo):
    parsed = urlsplit(url)
    root = repository(repo)
    path = unquote(parsed.path)
    if (parsed.scheme != 'https' or parsed.netloc.lower() != urlsplit(root).netloc.lower()
            or parsed.username or parsed.password or parsed.fragment or parsed.query
            or '%' in path or '\\' in path or any(p in ('.', '..') for p in path.split('/'))
            or any(ord(c) < 32 for c in url)):
        raise ValueError(tr('The Gitea download URL is outside the trusted source.'))
    relative = urlsplit(root).path
    if not (path.startswith(relative + '/releases/download/')
            or path.startswith('/api/v1/repos' + relative + '/releases/')
            or re.fullmatch(r'/attachments/[0-9a-fA-F-]{36}', path)):
        raise ValueError(tr('The Gitea download URL is outside the trusted source.'))
    return url


def asset_url(repo, asset):
    url = checked_url(asset['browser_download_url'], repo)
    path = urlsplit(url).path
    if path.startswith('/attachments/'):
        if path != '/attachments/' + str(asset.get('uuid', '')):
            raise ValueError(tr('The attachment UUID does not match the release.'))
    elif not path.startswith(urlsplit(repository(repo)).path + '/releases/download/'):
        raise ValueError(tr('The attachment does not belong to the selected repository.'))
    return url


def fetch(url, limit, repo, token=None):
    checked_url(url, repo)
    class Redirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            checked_url(newurl, repo)
            request = super().redirect_request(req, fp, code, msg, headers, newurl)
            if request is not None:
                request.remove_header('Authorization')
            return request
    request = Request(url, headers={'User-Agent': 'calibre-github-plugin-updater/0.3.4'})
    token = TOKENS.get(origin(repo), '') if token is None else token
    if token:
        if not re.fullmatch(r'[A-Za-z0-9_]{1,512}', token):
            raise ValueError(tr('Invalid Gitea token format.'))
        request.add_unredirected_header('Authorization', 'token ' + token)
    try:
        with build_opener(Redirect()).open(request, timeout=30) as response:
            checked_url(response.url, repo)
            data = response.read(limit + 1)
    except HTTPError as error:
        if error.code in (401, 403):
            raise ValueError(tr('Gitea access denied. Check this host’s token and repository permissions.')) from None
        if error.code == 404:
            raise ValueError(tr('No stable Gitea release was found, or the repository is not accessible.')) from None
        raise
    if len(data) > limit:
        raise ValueError(tr('The download exceeds the size limit.'))
    return data
