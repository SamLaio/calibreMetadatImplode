"""Anobii Fetcher 1.1.0 by Civa Lin (MIT, see COPYING), rewritten for Python 3.
https://www.mobileread.com/forums/showthread.php?t=220081
"""
from contextlib import closing
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from time import monotonic
from urllib.parse import quote, urlsplit

from calibre.ebooks.metadata import check_isbn
from calibre.ebooks.metadata.book.base import Metadata
from calibre.ebooks.metadata.sources.base import Source
from calibre.utils.date import parse_date
from calibre.utils.ipc.launch import Worker


def _(message):
    return message


try:
    load_translations()
except NameError:
    pass


def valid_id(value):
    return re.fullmatch('[a-fA-F0-9]{18}', value or '')


def read_book(book):
    title = book['name'].strip()
    authors = book.get('author') or []
    if not isinstance(authors, list):
        authors = [authors]
    names = [a.get('name') if isinstance(a, dict) else a for a in authors]
    key = urlsplit(book['url']).path.rstrip('/').split('/')[-1]
    if not title or not valid_id(key):
        raise ValueError(_('Invalid Anobii book'))
    mi = Metadata(title, [n.strip() for n in names if isinstance(n, str) and n.strip()])
    mi.set_identifier('anobii_id', key)
    mi.isbn = check_isbn(book.get('isbn') or '')
    publisher = book.get('publisher')
    mi.publisher = publisher.get('name') if isinstance(publisher, dict) else publisher
    mi.comments = book.get('description') or None
    if book.get('datePublished'):
        try:
            mi.pubdate = parse_date(book['datePublished'], assume_utc=True)
        except (ValueError, OverflowError):
            pass
    return mi


class AnobiiMetaSource(Source):
    name = 'Anobii Fetcher'
    description = _('Download metadata and covers from Anobii')
    author = 'Civa Lin (林雪凡), SamLiao & Codex'
    version = (1, 1, 0, 2)
    minimum_calibre_version = (9, 19, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    capabilities = frozenset(['identify', 'cover'])
    touched_fields = frozenset(['title', 'authors', 'pubdate', 'comments', 'publisher',
                                'identifier:isbn', 'identifier:anobii_id'])
    cached_cover_url_is_reliable = True

    def get_book_url(self, identifiers):
        key = identifiers.get('anobii_id')
        if valid_id(key):
            return 'anobii_id', key, 'https://www.anobii.com/en/books/' + key

    def lookup(self, title, authors, identifiers, abort, timeout):
        link = self.get_book_url(identifiers)
        query = check_isbn(identifiers.get('isbn') or '') or ' '.join(filter(None, [title, *(authors or [])])).strip()
        if abort.is_set() or not (link or query):
            return []
        url = link[2] if link else 'https://www.anobii.com/en/search/' + quote(query, safe='') + '/books'
        worker = Worker()
        worker.exe_name = 'calibre-debug'
        exe = worker.executable
        cmd = [exe] if isinstance(exe, str) else list(exe)
        with tempfile.TemporaryDirectory() as tmp:
            script, output = Path(tmp) / 'render.py', Path(tmp) / 'books.json'
            script.write_bytes(self.load_resources(['render.py'])['render.py'])
            env = dict(os.environ, QT_QPA_PLATFORM='offscreen')
            with subprocess.Popen(cmd + ['-e', str(script), url, str(output), str(timeout)],
                                  env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)) as proc:
                deadline = monotonic() + timeout + 3
                while proc.poll() is None:
                    if abort.wait(0.1) or monotonic() >= deadline:
                        proc.terminate()
                        return []
            if proc.returncode:
                raise RuntimeError(_('Anobii browser failed to start or render'))
            return json.loads(output.read_text(encoding='utf-8'))

    def results(self, log, title, authors, identifiers, abort, timeout):
        try:
            books = self.lookup(title, authors, identifiers, abort, timeout)
        except Exception:
            log.exception(_('Anobii search failed'))
            return
        for rank, book in enumerate(books):
            if abort.is_set():
                return
            try:
                mi = read_book(book)
                key = mi.get_identifiers()['anobii_id']
                cover = book.get('image') or ''
                if cover.startswith('https://media.anobii.com/covers/'):
                    self.cache_identifier_to_cover_url(key, cover)
                    mi.has_cover = True
                if mi.isbn:
                    self.cache_isbn_to_identifier(mi.isbn, key)
                mi.source_relevance = rank
                self.clean_downloaded_metadata(mi)
                yield mi
            except Exception:
                log.exception(_('Anobii book parsing failed'))

    def identify(self, log, result_queue, abort, title=None, authors=None, identifiers=None, timeout=30):
        for mi in self.results(log, title, authors, identifiers or {}, abort, timeout):
            result_queue.put(mi)

    def get_cached_cover_url(self, identifiers):
        key = identifiers.get('anobii_id') or self.cached_isbn_to_identifier(identifiers.get('isbn'))
        if key:
            return self.cached_identifier_to_cover_url(key)

    def download_cover(self, log, result_queue, abort, title=None, authors=None, identifiers=None,
                       timeout=30, get_best_cover=False):
        identifiers = identifiers or {}
        url = self.get_cached_cover_url(identifiers)
        if not url:
            for mi in self.results(log, title, authors, identifiers, abort, timeout):
                url = self.get_cached_cover_url(mi.get_identifiers())
                if url:
                    break
        if url and not abort.is_set() and url.startswith('https://media.anobii.com/covers/'):
            try:
                with closing(self.browser.open_novisit(url, timeout=timeout)) as response:
                    data = response.read(16000001)
                if not abort.is_set() and len(data) <= 16000000 and data.startswith((b'\xff\xd8', b'\x89PNG', b'RIFF')):
                    result_queue.put((self, data))
            except Exception:
                log.exception(_('Anobii cover download failed'))
