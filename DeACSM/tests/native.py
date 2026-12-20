from pathlib import Path
from calibre.gui2 import Application
from calibre.customize.ui import add_plugin
from calibre.utils.config import config_dir
from qt.core import QPushButton

root = Path(__file__).resolve().parents[2]
if not Path(config_dir).resolve().is_relative_to(root / 'dist'):
    raise SystemExit('請使用 dist 下的獨立 calibre 設定目錄。')
app = Application([])
plugin = add_plugin(str(root / 'dist/DeACSM.zip'))
if plugin.name != 'ACSM Input' or plugin.version != (0, 1, 1, 1):
    raise AssertionError((plugin.name, plugin.version))
widget = plugin.config_widget()
buttons = [b.text() for b in widget.findChildren(QPushButton)]
print(buttons)
if '連結 Digital Editions 帳號' not in buttons:
    raise AssertionError(buttons)
