from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from calibre.customize.ui import add_plugin, run_plugins_on_postadd, run_plugins_on_postconvert, run_plugins_on_postimport
from calibre.db.legacy import LibraryDatabase
from calibre.ebooks.metadata.book.base import Metadata
from calibre.utils.config import config_dir

root = Path(__file__).resolve().parents[2]
profile = Path(config_dir).resolve()
if not profile.is_relative_to(root / 'dist'):
    raise RuntimeError('Use an isolated profile inside dist/')
plugin = add_plugin(str(root / 'dist/SaumeZipToCbz-1_0_0_2.zip'))
assert plugin.version == (1, 0, 0, 2)
library = LibraryDatabase(str(profile / 'Library'))
db = library.new_api
archive = BytesIO()
with ZipFile(archive, 'w') as z:
    z.writestr('page.png', b'page')
data = archive.getvalue()
rar = b'Rar!\x1a\x07\x00fixture'
def book(title):
    key = db.create_book_entry(Metadata(title, ['Saume']))
    db.add_format(key, 'ZIP', BytesIO(data), run_hooks=False)
    return key

try:
    untouched = book('Other')
    key = book('Both')
    db.add_format(key, 'RAR', BytesIO(rar), run_hooks=False)
    run_plugins_on_postadd(db, key, {'ZIP': None, 'rar': None})
    assert db.format(key, 'CBZ') == db.format(key, 'ZIP') == data
    assert db.format(key, 'CBR') == db.format(key, 'RAR') == rar
    assert not db.has_format(untouched, 'CBZ')
    db.add_format(key, 'CBZ', BytesIO(b'existing'), run_hooks=False)
    run_plugins_on_postimport(db, key, 'zip')
    assert db.format(key, 'CBZ') == b'existing'
    run_plugins_on_postimport(db, untouched, 'zip')
    assert db.format(untouched, 'CBZ') == data
    converted = book('Converted')
    run_plugins_on_postconvert(db, converted, 'zip')
    assert db.format(converted, 'CBZ') == data
    print('postadd, postimport, postconvert, originals, no overwrite, scope OK')
finally:
    library.close()
