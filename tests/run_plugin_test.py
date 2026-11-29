"""Run a source test with its built gettext catalog; defaults to zh_TW."""
import gettext
import importlib
import io
import os
from pathlib import Path
import runpy
import sys
import types
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build_release


def main():
    filename = Path(sys.argv[1]).resolve()
    folder = filename.parents[1]
    source = folder / 'src'
    namespace = next(source.glob('plugin-import-name-*.txt')).stem.removeprefix('plugin-import-name-')
    if namespace == 'embed_metadata_safe':
        source = source / namespace
    sys.dont_write_bytecode = True
    project = next(p for p in build_release.PROJECTS if p['source'].parent == folder)
    try:
        from calibre.customize.zipplugin import loader
    except ImportError:
        parent = types.ModuleType('calibre_plugins')
        parent.__path__ = []
        sys.modules.setdefault('calibre_plugins', parent)
        package = types.ModuleType('calibre_plugins.' + namespace)
        package.__path__ = [str(source)]
        sys.modules[package.__name__] = package
    else:
        loader.load(str(project['output']))
    language = os.environ.get('CALIBRE_OVERRIDE_LANG') or 'zh_TW'
    with ZipFile(project['output']) as archive:
        try:
            data = archive.read('translations/' + language + '.mo')
        except KeyError:
            translator = gettext.NullTranslations()
        else:
            translator = gettext.GNUTranslations(io.BytesIO(data))
    helper = importlib.import_module('calibre_plugins.' + namespace + '.i18n')
    helper._ = translator.gettext
    if hasattr(helper, 'tr'):
        helper.tr = translator.gettext
    sys.path.insert(0, str(filename.parent))
    sys.argv = [str(filename)]
    runpy.run_path(str(filename), run_name='__main__')


if __name__ == '__main__':
    main()
