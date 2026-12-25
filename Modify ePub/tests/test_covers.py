import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    'calibre_plugins.modify_epub', ROOT / 'Modify ePub/src/__init__.py',
    submodule_search_locations=[str(ROOT / 'Modify ePub/src')])
plugin = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = plugin
spec.loader.exec_module(plugin)
from lxml import etree
from calibre_plugins.modify_epub.container import ExtendedContainer
from calibre_plugins.modify_epub.covers import CoverUpdater
from calibre_plugins.modify_epub import jacket
from calibre_plugins.modify_epub.modify import BookModifier
from calibre.ebooks.oeb.transforms.cover import CoverManager
import calibre.ebooks.oeb.polish.opf as opf


class CoverTests(unittest.TestCase):
    def test_jacket_reading_order(self):
        guide = '<guide><reference type="cover" href="first.xhtml"/></guide>'
        marker = '<meta name="calibre-content" content="jacket"/>'
        for case, version, prop, end, expected in (
            ('no cover', '2.0', '', False, ['calibre_jacket', 'first', 'last']),
            ('guide', '2.0', '', False, ['first', 'calibre_jacket', 'last']),
            ('title page', '3.0', 'calibre:title-page', False, ['first', 'calibre_jacket', 'last']),
            ('landmark', '3.0', '', False, ['first', 'calibre_jacket', 'last']),
            ('append', '3.0', '', True, ['first', 'last', 'calibre_jacket']),
            ('replace', '3.0', '', True, ['first', 'last']),
        ):
            with self.subTest(case=case), tempfile.TemporaryDirectory(dir=ROOT / 'dist') as folder:
                root = Path(folder)
                (root / 'META-INF').mkdir()
                (root / 'META-INF/container.xml').write_text(
                    '<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
                    '<rootfile full-path="book.opf" media-type="application/oebps-package+xml"/>'
                    '</rootfiles></container>')
                nav = ''
                if case == 'landmark':
                    nav = '<item id="nav" href="toc/nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
                    (root / 'toc').mkdir()
                    (root / 'toc/nav.xhtml').write_text(
                        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">'
                        '<head/><body><nav epub:type="landmarks"><a epub:type="cover" href="../first.xhtml#start">'
                        'Cover</a></nav></body></html>')
                (root / 'book.opf').write_text(
                    f'<package xmlns="http://www.idpf.org/2007/opf" version="{version}"><manifest>'
                    f'<item id="first" href="first.xhtml" media-type="application/xhtml+xml" properties="{prop}"/>'
                    f'<item id="last" href="last.xhtml" media-type="application/xhtml+xml"/>{nav}</manifest>'
                    '<spine><itemref idref="first"/><itemref idref="last"/></spine>'
                    f'{guide if case == "guide" else ""}</package>')
                for page in ('first', 'last'):
                    meta = marker if case == 'replace' and page == 'first' else ''
                    (root / (page + '.xhtml')).write_text(
                        f'<html xmlns="http://www.w3.org/1999/xhtml"><head>{meta}</head><body/></html>')
                book = ExtendedContainer(folder, Mock())
                with patch.object(jacket, 'render_jacket', return_value='updated'):
                    jacket.add_replace_jacket(book, Mock(), None, None, end)
                self.assertEqual([item.get('id') for item in book.get_spine_items()], expected)
                self.assertEqual(book.get_raw('first.xhtml' if case == 'replace' else 'jacket.xhtml'), 'updated')

    def test_remove_cover_constructor_and_call(self):
        container = SimpleNamespace(is_drm_encrypted=lambda: False)
        job = SimpleNamespace(log=Mock())
        with patch.object(CoverUpdater, 'remove_existing_cover') as remove:
            self.assertTrue(BookModifier._remove_cover(job, container))
            remove.assert_called_once()

    def test_body_text_ignores_style_and_title_without_editing_document(self):
        document = etree.fromstring(b'<html xmlns="http://www.w3.org/1999/xhtml"><body>'
                                    b'<style>img {width: 100%}</style><title>Cover</title>'
                                    b'<img src="cover.jpg"/></body></html>')
        original = etree.tostring(document)
        container = SimpleNamespace(get_parsed_etree=lambda name: document)
        self.assertFalse(ExtendedContainer.get_body_text(container, 'cover.xhtml'))
        self.assertEqual(etree.tostring(document), original)

    def test_titlepage_old_and_new_metadata_api(self):
        for modern in (False, True):
            for svg in (False, True):
                with self.subTest(modern=modern, svg=svg), tempfile.TemporaryDirectory(dir=ROOT / 'dist') as folder:
                    container = SimpleNamespace(root=folder)
                    opts = SimpleNamespace(no_svg_cover=not svg, preserve_cover_aspect_ratio=True)
                    updater = CoverUpdater(Mock(), container, None, '中文 & 100% 封面', opts)
                    updater.text_folder = ''
                    template = '<html lang="__lang__"><head><title>__title__</title></head><body><img src="%s" /></body></html>'
                    def fill(text, title, language):
                        return text.replace('__title__', title.replace('&', '&amp;').replace('%', '%%')).replace('__lang__', language)
                    if modern:
                        context = patch.object(opf, 'get_book_language_tag', return_value='zh-TW', create=True)
                        metadata = patch.object(CoverManager, 'fill_metadata', side_effect=fill, create=True)
                    else:
                        context = patch.dict(sys.modules, {'calibre.ebooks.oeb.polish.opf': None})
                        metadata = patch.object(CoverManager, 'fill_metadata', create=True)
                        template = template.replace('__title__', 'Cover').replace('__lang__', 'en')
                    with context, metadata as method, patch.object(CoverManager, 'SVG_TEMPLATE', template), patch.object(CoverManager, 'NONSVG_TEMPLATE', template):
                        name = updater._create_titlepage('images/cover.jpg', 600, 800)
                    text = (Path(folder) / name).read_text(encoding='utf-8')
                    self.assertNotIn('__title__', text)
                    self.assertNotIn('__lang__', text)
                    self.assertIn('images/cover.jpg', text)
                    if modern:
                        method.assert_called_once_with(template, updater.title, 'zh-TW')
                        self.assertIn('中文 &amp; 100% 封面', text)
                    else:
                        method.assert_not_called()


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(CoverTests))
    raise SystemExit(not result.wasSuccessful())
