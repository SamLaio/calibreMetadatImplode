"""Read the public Anobii search and book pages in an isolated Qt browser."""
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

from calibre.gui2 import Application
from qt.core import QTimer, QUrl
from qt.webengine import QWebEnginePage


def main():
    url, destination, seconds = sys.argv[-3:]
    app = Application([])
    pages = []
    records = {}
    pending = set()
    searching = '/search/' in url

    def read(page):
        if page in pending:
            return
        pending.add(page)
        script = """Array.from(document.querySelectorAll('script[type="application/ld+json"]'), s => s.textContent)"""
        if searching:
            script = """Array.from(document.querySelectorAll('a[href*="/books/"]'), a => a.href)"""
        page.runJavaScript(script, lambda values: received(page, values))

    def received(page, values):
        nonlocal searching
        pending.discard(page)
        if not values:
            return
        if searching:
            links = []
            for link in values:
                u = urlsplit(link)
                if (u.scheme == 'https' and u.netloc == 'www.anobii.com' and u.path.startswith('/en/books/')
                        and len(u.path.strip('/').split('/')) == 5 and link not in links):
                    links.append(link)
            if links:
                searching = False
                pages.clear()
                for link in links[:3]:
                    open_page(link)
            return
        for value in values:
            try:
                book = json.loads(value)
            except ValueError:
                continue
            if isinstance(book, dict) and book.get('@type') == 'Book':
                records[page] = book
                if len(records) == len(pages):
                    app.quit()
                break

    def open_page(link):
        page = QWebEnginePage()
        pages.append(page)
        page.load(QUrl(link))

    open_page(url)
    timer = QTimer()
    timer.timeout.connect(lambda: [read(p) for p in list(pages) if p not in records])
    timer.start(300)
    QTimer.singleShot(max(1000, int(float(seconds) * 1000)), app.quit)
    app.exec()
    Path(destination).write_text(json.dumps([records[p] for p in pages if p in records]), encoding='utf-8')


if __name__ == '__main__':
    main()
