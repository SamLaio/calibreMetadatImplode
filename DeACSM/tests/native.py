from pathlib import Path
from calibre.gui2 import Application
from calibre.customize.ui import add_plugin
from calibre.utils.config import config_dir
from qt.core import QPushButton

root = Path(__file__).resolve().parents[2]
assert Path(config_dir).resolve().is_relative_to(root / 'dist')
app = Application([])
plugin = add_plugin(str(root / 'dist/DeACSM.zip'))
assert plugin.version == (0, 0, 16, 1)
widget = plugin.config_widget()
buttons = [b.text() for b in widget.findChildren(QPushButton)]
print(buttons)
assert any('連結 ADE 帳號' in s for s in buttons)
