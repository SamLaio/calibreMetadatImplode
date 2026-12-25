import hashlib
import json
import os
import struct
import tempfile
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

from calibre.constants import cache_dir, numeric_version
from calibre.utils.ipc.launch import Worker
from calibre.utils.localization import get_lang
from calibre.utils.resources import get_path
from calibre_plugins.traditional_chinese_supplement.shared_921 import VIEWER_TEXT, VIEWER_PLURALS


TRANSLATION_ENV = 'CALIBRE_TEST_TRANSLATION'


@lru_cache(maxsize=1)
def combined_po():
    # calibre 會用指定的 PO 取代整份主目錄，因此先保留安裝版的所有譯文。
    with ZipFile(get_path('localization/locales.zip', allow_user_override=False)) as archive:
        data = archive.read('zh_TW/messages.mo')
    # GNUTranslations 會捨棄複數原文，calibre 的翻譯器則會用它查找訊息。
    endian = '<' if data[:4] == b'\xde\x12\x04\x95' else '>'
    count, ids, values = struct.unpack_from(endian + 'III', data, 8)

    def strings(start):
        table = data[start:start + 8 * count]
        for length, pos in struct.iter_unpack(endian + 'II', table):
            yield data[pos:pos + length].decode('utf-8')

    catalog = dict(zip(strings(ids), strings(values)))
    header = catalog.pop('').replace('nplurals=1; plural=0;', 'nplurals=2; plural=(n != 1);')
    for key, value in VIEWER_TEXT.items():
        catalog.setdefault(key, value)
    for key, (plural, one, many) in VIEWER_PLURALS.items():
        catalog.setdefault(key + '\0' + plural, one + '\0' + many)

    def quote(text):
        return json.dumps(text, ensure_ascii=False)

    # 每筆附分隔註解，讓 calibre 的 msgfmt 套用檔頭編碼並清除前一筆情境。
    lines = ['msgid ""', 'msgstr ' + quote(header), '#']
    for key, value in catalog.items():
        context, _, key = key.rpartition('\x04')
        if context:
            lines.append('msgctxt ' + quote(context))
        key, _, plural = key.partition('\0')
        lines.append('msgid ' + quote(key))
        if plural:
            # 官方正體中文原有單一形式，兩種數量均沿用原譯。
            one, _, many = value.partition('\0')
            lines.extend(['msgid_plural ' + quote(plural), 'msgstr[0] ' + quote(one),
                          'msgstr[1] ' + quote(many or one)])
        else:
            lines.append('msgstr ' + quote(value))
        lines.append('#')
    return ('\n'.join(lines) + '\n').encode('utf-8')


def translation_path():
    data = combined_po()
    folder = Path(cache_dir()) / 'traditional_chinese_supplement'
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / (hashlib.sha256(data).hexdigest() + '.po')
    if not path.is_file() or path.read_bytes() != data:
        with tempfile.TemporaryDirectory(dir=folder) as temporary:
            tmp = Path(temporary) / path.name
            tmp.write_bytes(data)
            os.replace(tmp, path)
    return str(path)


def add_translation(env):
    lang = env.get('CALIBRE_OVERRIDE_LANG') or get_lang()
    if (numeric_version == (9, 21, 0) and TRANSLATION_ENV not in env
            and lang.lower().replace('-', '_') in ('zh_tw', 'zh_hant', 'zh_hant_tw')):
        env[TRANSLATION_ENV] = translation_path()


def install_worker_translation():
    # 只給內建閱讀器提供顯示用語，其他工作沿用原生環境與指令。
    original = Worker.env

    def environment(worker):
        env = original.__get__(worker)
        if not worker.gui or worker.job_name != 'ebook-viewer':
            return env
        try:
            add_translation(env)
        except Exception:
            import traceback
            traceback.print_exc()
        return env

    Worker.env = property(environment)
    return Worker, 'env', original, Worker.env
