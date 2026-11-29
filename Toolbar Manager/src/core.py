from calibre_plugins.toolbar_manager.i18n import _ as tr
from urllib.parse import quote, urlparse


PROJECT_PLUGINS = (
    'Toolbar Manager', 'Generate Cover', 'Skip ASCII Text Plugin', 'Extract ISBN',
    'Goodreads', 'AZW6 Image Merge', 'Embed Metadata Safe', 'Modify ePub',
    'Find Duplicates', 'EpubSplit', 'Count Pages', 'Send to Kindle',
)


def homepage_for(plugin):
    if plugin is None or not getattr(plugin, 'plugin_path', None):
        return None
    url = getattr(plugin, 'homepage', None)
    if isinstance(url, str):
        try:
            parsed = urlparse(url)
        except ValueError:
            parsed = None
        if parsed is not None and parsed.scheme in ('https', 'http') and parsed.netloc:
            return url
    if plugin.name in PROJECT_PLUGINS:
        return 'https://github.com/SamLaio/calibreMetadatImplode/tree/main/' + quote(plugin.name)
    return None


def change_layout(layout, name, operation):
    items = list(layout)
    if name not in items:
        return tuple(items)
    index = items.index(name)
    if operation == 'remove':
        items.pop(index)
    elif operation in ('left', 'right'):
        target = index + (-1 if operation == 'left' else 1)
        if 0 <= target < len(items):
            items[index], items[target] = items[target], items[index]
    else:
        raise ValueError(tr('Unsupported toolbar operation.'))
    return tuple(items)


def validate_removal(layouts, key, name, action):
    if key in getattr(action, 'dont_remove_from', ()):
        raise ValueError(tr('calibre does not allow removing this button from this location.'))
    if 'Preferences' not in layouts['toolbar'] and 'Preferences' not in layouts['menubar']:
        raise ValueError(tr('Keep a Preferences entry in a toolbar or menu bar.'))
    if 'Location Manager' not in layouts['toolbar-device'] and 'Location Manager' not in layouts['menubar-device']:
        raise ValueError(tr('Keep a Location Manager entry in the device toolbar or device menu bar.'))
