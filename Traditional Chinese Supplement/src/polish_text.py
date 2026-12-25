import re
from html import escape

from qt.core import QTextCursor


OPTIONS = {
    'embed': ('嵌入所有引用的字體(&E)', '內嵌書中使用的字型(&E)'),
    'smarten_punctuation': ('智慧型標點符號(&P)', '調整標點符號(&P)'),
    'metadata': ('更新書本的詮釋資料(&M)', '更新書籍中繼資料(&M)'),
    'jacket': ('加入/取代詮釋資料為「書本封面」頁面(&J)', '加入或取代書籍簡介頁(&J)'),
    'remove_unused_css': ('從書本移除未使用的 CSS 規則(&U)', '移除未使用的 CSS 規則(&U)'),
    'cleanup': ('Clean up book in&ternals', '清理書籍內部檔案(&T)'),
}

# Match the heading as well as the option so that unknown help stays intact.
HELP = {
    'polish': ('關於修整書本', '關於修整書籍',
               '建議在編輯完成後再修整書籍。支援 AZW3、EPUB 和 KEPUB 格式。'
               '</p><p>一般修整只會變更所選項目，不會像轉換格式那樣重新排版。「清理書籍內部檔案」會大幅修改原始碼。'
               '</p><p>若書庫同時有 EPUB 和 ORIGINAL_EPUB，會優先修整 ORIGINAL_EPUB。其他格式也會優先使用 ORIGINAL_* 原始檔。'
               '若要修整目前的版本，請先備份並移除書庫中的 ORIGINAL_* 檔案。'),
    'embed': ('嵌入使用到的字體', '內嵌字型',
              '在電腦上尋找書中使用但尚未內嵌的字型，將找到的字型加入書中。請先確認字型授權允許內嵌。'),
    'subset': ('子集化嵌入字體', '精簡內嵌字型',
               '每個字型只保留書中實際用到的字元，以縮小字型檔。例如，標題專用的字型只會保留標題中出現的字元。'
               '未使用的粗體或斜體字型可能會整個移除。</p><p>日後若新增文字，精簡後的字型可能缺少所需字元。建議完成編輯後再精簡。'),
    'smarten_punctuation': ('規範標點', '調整標點符號',
                            '將純文字中的引號、破折號、省略號及連續的連字號轉成適合排版的符號。請檢查轉換結果，尤其是縮寫開頭的單引號。'),
    'metadata': ('更新書籍詮釋資料', '更新書籍中繼資料',
                 '將書庫中最新的中繼資料寫入書籍檔案。可寫入的欄位依書籍格式而異。若也要更新封面，請另外勾選更新封面的選項。'),
    'do_cover': ('更新封面', '更新封面', '以書庫中的封面取代書中的封面。若找不到可辨識的封面，會插入新封面。'),
    'jacket': ('書本封面', '加入或取代書籍簡介頁',
               '在書籍開頭插入簡介頁，列出書名、作者、系列、標籤、評論等中繼資料。若已有簡介頁，會以新頁面取代。'),
    'remove_jacket': ('移除書本封面', '移除書籍簡介頁', '移除先前插入的書籍簡介頁，保留封面。'),
    'remove_unused_css': ('移除未使用的 CSS 規則', '移除未使用的 CSS 規則',
                          '從樣式表和 &lt;style&gt; 標籤中移除書中未使用的 CSS 規則。範本附帶的多餘規則可能會拖慢閱讀器。'),
    'compress_images': ('無損壓縮圖片', '無損壓縮圖片', '縮小書中的圖片檔，保留原有畫質。'),
    'add_soft_hyphens': ('加入軟連接符', '加入軟連字號', '在單字可斷行的位置加入軟連字號，讓不支援自動斷字的閱讀器在左右對齊文字時，也能維持較均勻的字距。'),
    'remove_soft_hyphens': ('刪除軟連接符', '移除軟連字號', '移除全書文字中的軟連字號。'),
    'upgrade_book': ('更新圖書內容', '升級書籍內部結構', '若格式支援，會升級書籍的內部結構，例如將 EPUB 2 升級為 EPUB 3。'),
    'cleanup': ('Clean up book internals', '清理書籍內部檔案',
                '修正未關閉的標籤等 HTML 錯誤，移除 HTML 和相關樣式表都未引用的圖片，並保留封面。'
                '</p><p>接著會檢查書籍並自動修正能處理的錯誤，略過編輯器中停用的檢查規則。無法自動修正的錯誤會列在報告中。'
                '</p><p>最後會重新排版 HTML、CSS 和 XML 原始碼。此操作可能會重新命名檔案，對書籍內部結構的影響較大。'),
}


def polish_help(name, text):
    if name in HELP:
        heading, title, body = HELP[name]
        if any(text.startswith(f'<{tag}>{label}</{tag[:2]}>')
               for tag in ('h3', 'h3 align="center"', 'h2 align="center"')
               for label in (heading, title)):
            return f'<h3>{title}</h3><p>{body}</p>'
    return text


REPORT = {
    'Fixing HTML': '正在修正 HTML',
    'All HTML files fixed': '已修正所有 HTML 檔案',
    'Removing unused images': '正在移除未使用的圖片',
    'Checking book and fixing errors': '正在檢查書籍並修正錯誤',
    '正在更新詮釋資料': '正在更新中繼資料',
    '詮釋資料已更新': '已更新中繼資料',
    '詮釋資料的封面已更新': '已更新書籍簡介頁',
    '設定封面': '正在設定封面',
    '插入詮釋資料封面': '正在插入書籍簡介頁',
    '已取代現存的詮釋資料封面': '已取代原有的書籍簡介頁',
    '已插入詮釋資料封面': '已插入書籍簡介頁',
    '移除詮釋資料的封面': '正在移除書籍簡介頁',
    '已移除詮釋資料的封面': '已移除書籍簡介頁',
    '沒有找到詮釋資料封面': '找不到書籍簡介頁',
    '智慧型標點符號': '正在調整標點符號',
    '正在內嵌已列入參考的字型': '正在內嵌書中使用的字型',
    '正在將內嵌字體子集化': '正在精簡內嵌字型',
    'Subsetting embedded fonts': '正在精簡內嵌字型',
    '沒有已嵌入的字體可以子集化': '沒有可精簡的內嵌字型',
    '移除無用的 CSS 規則': '正在移除未使用的 CSS 規則',
    '沒找到無用的CSS樣式': '沒有未使用的 CSS 樣式規則',
    '沒找到無用的 CSS 選擇器': '沒有未使用的 CSS 選擇器',
    '正在將圖片進行無損壓縮': '正在無損壓縮圖片',
    '正在升級書本，如果有辦法了話': '正在嘗試升級書籍內部結構',
    '刪除軟連字號': '正在移除軟連字號',
    '加入軟連字號': '正在加入軟連字號',
    'Downloading external resources': '正在下載外部資源',
    'Failed to download resources with error:': '無法下載外部資源，錯誤如下：',
    'Beautifying all files': '正在重新排版所有檔案的原始碼',
    'All files beautified': '已重新排版所有檔案的原始碼',
}


def report_line(text):
    match = re.fullmatch(r'Subsetting font: (.+)', text)
    if match:
        return f'正在精簡字型：{match[1]}'
    match = re.fullmatch(r'字型已經從\s*([\d.]+%)\s*原始大小縮減成(.+)了', text)
    if match:
        return f'字型「{match[2]}」已縮減至原始大小的 {match[1]}'
    match = re.fullmatch(r'Decreased the font (.+) to ([\d.]+%) of its original size', text)
    if match:
        return f'字型「{match[1]}」已縮減至原始大小的 {match[2]}'
    match = re.fullmatch(r'(?:已經將總字體大小縮減至原始的\s*|Reduced total font size to )([\d.]+%)(?:\s*了| of original)', text)
    if match:
        return f'所有字型的總容量已縮減至原來的 {match[1]}'
    match = re.fullmatch(r'字體 (.+) 已經子集化過了', text)
    if match:
        return f'字型「{match[1]}」已精簡過，無須再處理'
    return REPORT.get(text, text)


# 只對修整報告的完整訊息提供提示，不修改報告、剪貼簿或工作記錄。
REPORT_HINTS = {
    'No unused images found': '找不到未使用的圖片',
    'Removed one unused image': '已移除 1 張未使用的圖片',
    'Downloading one external resource': '正在下載 1 項外部資源',
    'Successfully downloaded all resources': '已成功下載所有資源',
    'Failed to download some resources, see details below:': '部分資源下載失敗，詳情如下：',
    'Failed to download all resources, see details below:': '所有資源都下載失敗，詳情如下：',
    'No external resources found in book': '書中找不到外部資源',
    'No errors found': '找不到錯誤',
    'Found one error': '找到 1 個錯誤',
    'Fixed one error': '已修正 1 個錯誤',
    'One error could not be fixed automatically:': '有 1 個錯誤無法自動修正：',
    'Some checks are only run once there are no errors, so the book may have more problems than are listed above.': '部分檢查只會在沒有錯誤時執行，因此書中可能還有上述清單未列出的問題。',
}
COUNT_HINTS = {
    'Removed {} unused images': '已移除 {} 張未使用的圖片',
    'Downloading {} external resources': '正在下載 {} 項外部資源',
    'Found {} errors': '找到 {} 個錯誤',
    'Fixed {} errors': '已修正 {} 個錯誤',
    '{} errors could not be fixed automatically:': '有 {} 個錯誤無法自動修正：',
}


SIZE = r'([0-9]+(?:\.[0-9]+)? [KMGTPEZY]?B)'
REDUCTION = r'(?P<rate>-?[0-9]+\.[0-9]%) reduction'
IMAGE_HINTS = (
    (r'Skipping conversion of (.+) as (.+) already exists', '{1} 已存在，略過 {0} 的轉換'),
    (rf'(.+) converted to (.+) \[{SIZE} → {SIZE}, {REDUCTION}\]',
     '已將 {0} 轉換為 {1} [{2} → {3}，{4}]'),
    (r'Skipping animated GIF (.+): converting it to (JPEG|WEBP|PNG|jpg|jpeg|webp|png) would lose the animation',
     '略過 GIF 動畫 {0}，因為轉換為 {1} 會失去動畫效果'),
    (rf'(.+) compressed from {SIZE} to {SIZE} \[{REDUCTION}\]',
     '已將 {0} 從 {1} 壓縮至 {2} [{3}]'),
    (rf'PNG conversion: ([0-9]+) files? converted, total size changed from {SIZE} to {SIZE} \[{REDUCTION}\]',
     'PNG 轉換：已轉換 {0} 個檔案，總大小從 {1} 變為 {2} [{3}]'),
    (r'PNG conversion: ([0-9]+) files? converted, no size change', 'PNG 轉換：已轉換 {0} 個檔案，大小不變'),
    (rf'Total image filesize increased from {SIZE} to {SIZE} \[([0-9]+\.[0-9]%) increase, ([0-9]+) images changed\]',
     '圖片檔案總大小從 {0} 增至 {1} [增加 {2}，已變更 {3} 張圖片]'),
    (r'Failed to parse the SVG image (.+), not removing any images, as it might reference them',
     '無法剖析 SVG 圖片 {}。該圖片可能參照其他圖片，因此不移除任何圖片'),
    (r'Removing unused image: (.+)', '正在移除未使用的圖片：{}'),
)


def image_hint(text):
    # 檔名可能包含分隔詞。無法辨識邊界時，保留原文。
    if len(text) > 4096 or '\u2028' in text:
        return
    if text.startswith('Skipping conversion of ') and text.count(' as ') != 1:
        return
    if text.count(' converted to ') > 1 or text.count('Removing unused image: ') > 1:
        return
    for pattern, target in IMAGE_HINTS:
        match = re.fullmatch(pattern, text)
        if match:
            values = list(match.groups())
            if 'rate' in match.re.groupindex:
                # 圖片轉檔後也可能變大。只在提示中改用正向的增幅。
                rate = match['rate']
                values[-1] = '增加 ' + rate[1:] if rate.startswith('-') else '減少 ' + rate
            hint = target.format(*values)
            return '<p>' + escape(hint) + '</p>' if '<' in hint or '&' in hint else hint


def report_hint(view, pos):
    block = view.cursorForPosition(pos).block()
    if block.blockNumber() <= 0:
        return  # 第一段是書名。
    text = block.text()
    if text in REPORT_HINTS:
        return REPORT_HINTS[text]
    if re.fullmatch(r'\[Info\] .+?: .+', text):
        return '資訊'
    for source, target in COUNT_HINTS.items():
        left, right = source.split('{}')
        match = re.fullmatch(re.escape(left) + '([0-9]+)' + re.escape(right), text)
        if match:
            return target.format(match[1])
    return image_hint(text)


def translate_report(dialog):
    # calibre renders the book title in the first block. Leave it and the raw job log alone.
    document = dialog.view.document()
    block = document.begin().next()
    while block.isValid():
        text = block.text()
        translated = '\u2028'.join(report_line(line) for line in text.split('\u2028'))
        if translated != text:
            cursor = QTextCursor(block)
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
            cursor.insertText(translated)
        block = block.next()
    if dialog.log_button.text() in ('查看完整的日志(&L)', '查看完整的日誌(&L)', 'View full &log'):
        dialog.log_button.setText('查看完整記錄(&L)')
    old = dialog.backup_msg.text()
    new = old.replace('如果再次進行修整，修整將進行基於原始書本。', '再次修整時，會以原始檔為準。')
    if new != old:
        dialog.backup_msg.setText(new)
