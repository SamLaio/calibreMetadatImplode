from calibre.customize.ui import add_plugin
from calibre.utils.config import config_dir
from pathlib import Path
from threading import Event
from queue import Queue
import logging

root = Path(__file__).resolve().parents[2]
assert Path(config_dir).resolve().is_relative_to(root / 'dist')
plugin = add_plugin(str(root / 'dist/Anobii Fetcher.zip'))
q, abort = Queue(), Event()
log = logging.getLogger('anobii')
plugin.identify(log, q, abort, identifiers={'isbn': '9780618153985'})
mi = q.get_nowait()
print(mi.title, mi.authors, mi.isbn, mi.publisher, mi.pubdate)
assert mi.isbn == '9780618153985' and 'Fellowship' in mi.title
plugin.download_cover(log, q, abort, identifiers=mi.get_identifiers())
print('Cover bytes:', len(q.get_nowait()[1]))
