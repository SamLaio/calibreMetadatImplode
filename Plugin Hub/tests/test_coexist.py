from pathlib import Path
from tempfile import TemporaryDirectory

from calibre.gui2 import Application
from calibre.customize.ui import add_plugin
from calibre.utils.config import JSONConfig, config_dir
from unittest.mock import patch

dist = Path(__file__).resolve().parents[2] / 'dist'
if not Path(config_dir).resolve().is_relative_to(dist):
    raise RuntimeError('Use an isolated profile in dist/')
app = Application([])
old = add_plugin(str(dist / 'GitHub Plugin Updater-zh_TW-release.zip'))
hub = add_plugin(str(dist / 'Plugin Hub.zip'))
assert old.name == 'GitHub Plugin Updater' and old.version == (0, 3, 7)
assert hub.name == 'Plugin Hub' and hub.version == (0, 4, 10)
from calibre_plugins.plugin_hub import ui
from calibre_plugins.github_plugin_updater import ui as old_ui
assert ui is not old_ui
with TemporaryDirectory(dir=dist) as tmp:
    def config(name):
        return JSONConfig(name, base_path=tmp)

    with patch.object(ui, 'config_dir', tmp), patch.object(ui, 'JSONConfig', config):
        legacy = config('plugins/github_plugin_updater')
        legacy.update(dict(sources=[], bindings={'Example': {'source': 'github:test/repo'}},
                           github_token='example', backup_dir='backups', auto_backup=False))
        legacy.commit()
        before = (Path(tmp) / 'plugins/github_plugin_updater.json').read_bytes()
        prefs = ui.hub_preferences()
        assert dict(prefs) == dict(legacy)
        prefs['sources'] = ['Example/Hub']
        assert (Path(tmp) / 'plugins/github_plugin_updater.json').read_bytes() == before
        legacy['github_token'] = 'changed'
        assert ui.hub_preferences()['github_token'] == 'example'
        assert ui.hub_preferences()['sources'] == ['Example/Hub']
        prefs.clear()
        prefs.commit()
        assert not ui.hub_preferences()
print('Coexistence and one-time settings import passed')
