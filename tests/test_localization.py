"""Run with calibre-debug after build_release.py; uses only a dist/ profile."""
import ast
import gettext
import importlib
import io
import json
import os
import string
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT))
import build_release
from calibre.customize.zipplugin import loader
from calibre.utils.config import config_dir

if not Path(config_dir).resolve().is_relative_to(ROOT / 'dist'):
    raise RuntimeError('Use an isolated calibre profile inside dist/.')

TARGETS = {'CBZ Output', 'Custom Column Layout', 'Embed Metadata Safe', 'Enhanced Search and Replace',
           'Export Folder', 'GitHub Plugin Updater', 'Plugin Hub', 'Plugin Backup',
           'Skip ASCII Text Plugin', 'Tag Cloud', 'Toolbar Manager', 'Virtual Library Builder'}

class LocalizationTests(unittest.TestCase):
    def test_catalog_placeholders_and_packaging(self):
        for project in build_release.PROJECTS:
            if project['name'] not in TARGETS:
                continue
            with self.subTest(plugin=project['name']), ZipFile(project['output']) as archive:
                self.assertFalse(any(p.endswith(('.po', '.pot', '.pyc')) or p.startswith('.')
                                     or '__pycache__' in p for p in archive.namelist()))
                catalogs = [gettext.GNUTranslations(io.BytesIO(archive.read('translations/' + lang + '.mo')))
                            for lang in ('zh_TW', 'zh_Hant', 'zh_Hant_TW')]
                messages = set()
                for filename in archive.namelist():
                    if not filename.endswith('.py'):
                        continue
                    tree = ast.parse(archive.read(filename).decode('utf-8-sig'))
                    for node in ast.walk(tree):
                        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                                and node.func.id == 'tr' and node.args and isinstance(node.args[0], ast.Constant)):
                            messages.add(node.args[0].value)
                for message in messages:
                    for catalog in catalogs:
                        self.assertIn(message, catalog._catalog)
                        translated = catalog.gettext(message)
                        def fields(value):
                            return sorted((name, spec, conv) for _, name, spec, conv in string.Formatter().parse(value)
                                          if name is not None)
                        self.assertEqual(fields(message), fields(translated), message)

    def test_actual_zip_loader_uses_calibre_language(self):
        chinese = os.environ.get('CALIBRE_OVERRIDE_LANG', '').startswith('zh_')
        for project in build_release.PROJECTS:
            if project['name'] not in TARGETS:
                continue
            with self.subTest(plugin=project['name']):
                plugin = loader.load(str(project['output']))
                namespace = next(project['source'].glob('plugin-import-name-*.txt')).stem.removeprefix('plugin-import-name-')
                helper = importlib.import_module('calibre_plugins.' + namespace + '.i18n')
                ui_module = 'core' if namespace == 'cbz_output' else 'main' if namespace == 'text_regex_p0' else 'ui'
                importlib.import_module('calibre_plugins.' + namespace + '.' + ui_module)
                if namespace == 'embed_metadata_safe':
                    value = helper.build_texts().cancel_button_label
                    self.assertEqual(value, '取消' if chinese else 'Cancel')
                elif namespace == 'tag_cloud':
                    value = helper._('All')
                    self.assertEqual(value, '全部' if chinese else 'All')
                elif namespace == 'virtual_library_builder':
                    core = importlib.import_module('calibre_plugins.' + namespace + '.core')
                    self.assertEqual(core.condition('#flag', 'bool', 'eq', 'Yes'), '#flag:true')
                    self.assertEqual(core.condition('#flag', 'bool', 'eq', '是'), '#flag:true')
                self.assertEqual(tuple(plugin.version), tuple(json.loads((ROOT / 'dist/plugins.json').read_text(encoding='utf8'))['plugins'][build_release.PROJECTS.index(project)]['version']))

if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LocalizationTests))
    sys.exit(not result.wasSuccessful())
