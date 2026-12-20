"""Private settings snapshot shared by the two standalone updater ZIPs."""
import json
import re
import shutil
import tempfile
from pathlib import Path

from .i18n import _ as tr

CONFIG_SUFFIXES = {'.json', '.ini', '.cfg', '.xml', '.db', '.sqlite', '.yaml', '.yml', '.toml', '.prefs'}
RESERVED = {'', 'resources', 'cache', 'logs'}


def key(name):
    return re.sub(r'[\s_-]+', '', name.casefold())


def check_path(path):
    if path.is_symlink() or getattr(path, 'is_junction', lambda: False)():
        raise ValueError(tr('Unsafe settings link: ') + str(path))
    if path.is_dir() and (path / 'metadata.db').exists():
        raise ValueError(tr('Library in settings folder: ') + str(path))


def private_paths(root, names):
    keys = {key(name) for name in names} - RESERVED
    for path in root.iterdir():
        if path.suffix.lower() == '.zip':
            continue
        stem = key(path.stem)
        private_file = path.suffix.lower() in CONFIG_SUFFIXES and (
            stem in keys or
            ('crosspointreader' in keys and stem == 'crosspointreaderdevices') or
            ('diapseditingtoolbag' in keys and path.name.lower().startswith('diaps_editing_toolbag_')))
        if key(path.name) in keys or private_file:
            check_path(path)
            yield path


def copy_tree(source, dest):
    check_path(source)
    if source.is_dir():
        dest.mkdir(mode=0o700, parents=True)
        for child in source.iterdir():
            copy_tree(child, dest / child.name)
    elif source.is_file():
        dest.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with source.open('rb') as src, dest.open('xb') as dst:
            shutil.copyfileobj(src, dst)
        shutil.copystat(source, dest)
    else:
        raise ValueError(tr('Unsupported settings file: ') + str(source))


class Settings:
    def __init__(self, plugin_dir, backup, old, new):
        self.root = Path(plugin_dir)
        self.saved = backup / 'settings' / 'plugins'
        self.old, self.new = old, new
        self.acsm = (old, new) == ('DeACSM', 'ACSM Input')
        if old != new and (key(new) in RESERVED or new.endswith(('.', ' ')) or
                           re.search(r'[\\/:*?"<>|\x00-\x1f]', new) or new.lower().endswith('.zip')):
            raise ValueError(tr('Invalid settings destination: ') + str(new))
        self.paths = list(private_paths(self.root, (old, new)))
        if self.paths:
            self.saved.mkdir(mode=0o700, parents=True)
        for path in self.paths:
            if self.saved.resolve().is_relative_to(path.resolve()):
                raise ValueError(tr('Backup is inside plugin settings: ') + str(path))
            copy_tree(path, self.saved / path.name)

    def migrate(self):
        if not self.paths or self.old == self.new:
            return
        for path in private_paths(self.saved, (self.old,)):
            suffix = '' if path.is_dir() else path.suffix
            stem = path.name if path.is_dir() else path.stem
            if self.acsm:
                dest = self.root / 'ACSMInput'
                if suffix.lower() == '.json':
                    dest = dest / 'ACSMInput.json'
            else:
                name = self.new
                if '_' in stem or '-' in stem:
                    name = name.replace(' ', '_' if '_' in stem else '-')
                elif ' ' not in stem and ' ' in self.old:
                    name = name.replace(' ', '')
                if stem.islower():
                    name = name.lower()
                dest = self.root / (name + suffix)
            if dest != self.root / path.name:
                if dest.parent != self.root:
                    check_path(dest.parent)
                self.merge(path, dest)

    def merge(self, source, dest):
        check_path(dest)
        if source.is_dir():
            dest.mkdir(mode=0o700, parents=True, exist_ok=True)
            for child in source.iterdir():
                if self.acsm and child.name == 'modules' and dest == self.root / 'ACSMInput':
                    continue  # Obsolete runtime dependencies, retained only in the backup.
                self.merge(child, dest / child.name)
            return
        if dest.exists():
            raise FileExistsError(tr('Settings already exist: ') + str(dest))
        copy_tree(source, dest)
        if self.acsm and dest == self.root / 'ACSMInput/ACSMInput.json':
            data = json.loads(dest.read_text(encoding='utf-8-sig'))
            if not isinstance(data, dict):
                raise ValueError(tr('Invalid DeACSM settings'))
            if data.get('path_to_account_data') and Path(data['path_to_account_data']) == self.root / 'DeACSM/account':
                data['path_to_account_data'] = str(dest.parent / 'account')
                dest.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

    def restore(self):
        # Stage before replacing live paths. Never recurse through a live link.
        current = set(private_paths(self.root, (self.old, self.new)))
        for path in current.union(self.paths):
            with tempfile.TemporaryDirectory(dir=self.root) as temp:
                staged = Path(temp) / 'saved'
                if path in self.paths:
                    copy_tree(self.saved / path.name, staged)
                displaced = Path(temp) / 'failed'
                if path in current:
                    path.rename(displaced)
                if path in self.paths:
                    try:
                        staged.rename(path)
                    except OSError:
                        if displaced.exists():
                            displaced.rename(path)
                        raise
