import sys

from qt.core import QComboBox, QEvent, Qt, QToolTip

from calibre_plugins.traditional_chinese_supplement.catalog_921 import GUI_TEXT
from calibre_plugins.traditional_chinese_supplement.choice_display import DisplayDelegate


CONFIG_MODULES = frozenset('calibre.ai.' + name + '.config' for name in (
    'anthropic', 'google', 'grok', 'lm_studio', 'nvidia', 'ollama', 'open_router', 'openai', 'openai_compatible', 'venice',
))

# 僅限設定表單、狀態提示、驗證訊息及唯讀模型說明。保留模型名稱、識別碼和選項原值。
TEXT = {
    'An API key is required to use Anthropic AI': '使用 Anthropic AI 需要 API 金鑰',
    'Optional. Defaults to: {}': '可不填。預設為 {}',
    'API &URL:': 'API 網址(&U)：',
    'Model &choice strategy:': '模型選擇策略(&C)：',
    '&Model:': '模型(&M)：',
    '&Reasoning effort:': '推理強度(&R)：',
    'You must supply an API key to use Anthropic AI.': '請提供 API 金鑰才能使用 Anthropic AI。',
    'Image generation': '圖片產生',
    '&Image model:': '圖片模型(&I)：',
    'You must supply an API key to use Google AI.': '請提供 API 金鑰才能使用 Google AI。',
    'Model for &text tasks:': '文字工作使用的模型(&T)：',
    'Image &resolution:': '圖片解析度(&R)：',
    'Model for i&mage tasks:': '圖片工作使用的模型(&M)：',
    'You must supply an API key to use Grok.': '請提供 API 金鑰才能使用 Grok。',
    'The LM Studio URL, defaults to {}': 'LM Studio 網址，預設為 {}',
    'LM Studio &URL:': 'LM Studio 網址(&U)：',
    'T&emperature:': '溫度(&E)：',
    '&Refresh models': '重新整理模型清單(&R)',
    ' (and more)': ' （還有更多）',
    'Connection failed: {}': '連線失敗：{}',
    'No model specified': '未指定模型',
    'You must specify a model ID.': '請指定模型 ID。',
    'Selected model: {0}': '已選取的模型：{0}',
    'You must supply an API key to use NVIDIA.': '請提供 API 金鑰才能使用 NVIDIA。',
    'The Ollama URL, defaults to {}': 'Ollama 網址，預設為 {}',
    'Ollama &URL:': 'Ollama 網址(&U)：',
    'Enter name of model to use': '輸入要使用的模型名稱',
    'HTTP headers to send to Ollama, one per line': '要傳送給 Ollama 的 HTTP 標頭，每行一個',
    'HTTP &Headers:': 'HTTP 標頭(&H)：',
    'You specify a model to use for text based tasks.': '請指定文字工作要使用的模型。',
    'Available models:': '可用模型：',
    'The model to use for generating images from text': '根據文字產生圖片時使用的模型',
    'The model to use for text related tasks': '處理文字相關工作時使用的模型',
    'Choose a model': '選擇模型',
    'Free': '免費',
    'input tokens': '輸入詞元',
    'output tokens': '輸出詞元',
    'input images': '輸入圖片',
    'output image tokens': '輸出圖片詞元',
    'Created:': '建立時間：',
    'Content moderated:': '內容審查：',
    'Context length:': '上下文長度：',
    'Identifier:': '識別碼：',
    'See the model on': '前往下列網站查看模型',
    'Choose an AI model': '選擇 AI 模型',
    'Only &free': '僅顯示免費模型(&F)',
    'Only &unmoderated': '僅顯示未審查內容的模型(&U)',
    'Search for models by name': '依名稱搜尋模型',
    '{0} of {1} models': '顯示 {0} 個模型，共 {1} 個',
    'An API key is required to use OpenRouter': '使用 OpenRouter 需要 API 金鑰',
    'Allow usage of providers that &store prompts': '允許使用會儲存提示詞的供應商(&S)',
    'Model for &image tasks:': '圖片工作使用的模型(&I)：',
    'Image model &strategy:': '圖片模型選擇策略(&S)：',
    'You must supply an API key to use OpenAI.': '請提供 API 金鑰才能使用 OpenAI。',
    'For example: {}': '例如 {}',
    'Optional. Sent as Authorization: Bearer <key>': '可不填。會以 Authorization: Bearer <key> 的形式傳送',
    'HTTP &headers:': 'HTTP 標頭(&H)：',
    'The server responded, but returned no models.': '伺服器已回應，但未傳回任何模型。',
    'Failed to refresh models: {}': '無法重新整理模型清單：{}',
    'No API URL': '未提供 API 網址',
    '{} per generated image': '每產生一張圖片收費 {}',
    'Supported aspect ratios:': '支援的長寬比：',
    'Supports reasoning:': '支援推理：',
    '&Blur adult content in generated images': '將產生圖片中的成人內容模糊化(&B)',
    'You must supply an API key to use Venice AI.': '請提供 API 金鑰才能使用 Venice AI。',
}

TOOLTIPS = {
    '<p>The model choice strategy controls how a model to query is chosen. Cheaper and faster models give lower quality results.':
        '<p>「模型選擇策略」決定如何選擇查詢使用的模型。費用較低且速度較快的模型產生的結果品質較低。',
    '<p>The quality of generated images. Higher quality images cost more and take longer to generate.':
        '<p>產生圖片的品質。品質越高，費用越高，產生圖片所需的時間也越長。',
}

# 依控制項、內碼及原文辨識固定選項。可編輯的模型名稱不在此列。
MODEL = {'': ('Automatic (based on model choice strategy)', '自動（依模型選擇策略）')}
CHOICES = {
    'anthropic': {'model_choice': MODEL},
    'google': {'image_model_choice': {'gemini': ('Gemini (has a free tier, can also edit images)', 'Gemini（提供免費方案，也能編輯圖片）')}},
    'grok': {
        'text_model_choice': MODEL,
        'image_resolution_choice': {'1k': ('Standard', '標準')},
        'image_model_choice': {'': ('Automatic (the newest image model)', '自動（最新的圖片模型）')},
    },
    'nvidia': {'text_model_choice': MODEL},
    'openai': {
        'text_model_choice': MODEL,
        'image_model_strategy_choice': {'high': ('Best quality', '最佳品質'), 'low': ('Cheaper and faster', '較便宜且較快')},
        'image_model_choice': {'': ('Automatic (based on the image model strategy)', '自動（依圖片模型選擇策略）')},
    },
}
SORT = {'cheapest': ('Cheapest', '費用最低'), 'oldest': ('Oldest', '最早推出'), 'expensive': ('Most expensive', '費用最高')}


CHAT_ERRORS = {
    'Response stopped for an unknown reason: {}': '回覆因不明原因中止：…',
    'The AI paused this response and it could not be resumed, so it is incomplete': 'AI 暫停了這次回覆且無法繼續，因此回覆內容不完整',
    'No suitable Gemini models found': '找不到適合的 Gemini 模型',
    'Result was blocked for reason: {}': '結果遭到封鎖，原因為 …',
    'No free models were found for text to text generation': '找不到可由文字產生文字的免費模型',
    'The response failed for an unknown reason': '回覆因不明原因失敗',
}
COVER_ERRORS = {
    'No Gemini models capable of image generation found': '找不到能產生圖片的 Gemini 模型',
    'No image was returned by the model: {}': '模型未傳回圖片：…',
    'The model {} cannot edit existing images': '模型 … 無法編輯現有圖片',
    'Grok models cannot edit existing images': 'Grok 模型無法編輯現有圖片',
    'No models capable of image generation found on OpenRouter': '在 OpenRouter 上找不到能產生圖片的模型',
    'No Venice AI models found for image generation': '找不到能產生圖片的 Venice AI 模型',
    'Venice AI models cannot edit existing images': 'Venice AI 模型無法編輯現有圖片',
}


CLAUDE_DESCRIPTIONS = {
    'The most capable Claude model, for the most demanding tasks. Note that it is expensive.':
        '功能最強的 Claude 模型，適合處理難度最高的工作。請注意，此模型費用高昂。',
    'The most capable Claude model (limited availability). For the most demanding tasks. Note that it is expensive.':
        '功能最強的 Claude 模型（僅限部分使用者使用），適合處理難度最高的工作。請注意，此模型費用高昂。',
    'An older generation of the most capable Claude model, for the most demanding tasks. Note that it is expensive.':
        '功能最強的 Claude 模型的較早版本，適合處理難度最高的工作。請注意，此模型費用高昂。',
    'An older generation of the most capable Claude model (limited availability). Note that it is expensive.':
        '功能最強的 Claude 模型的較早版本（僅限部分使用者使用）。請注意，此模型費用高昂。',
    'The flagship Claude model, combining high intelligence with reasonable cost.':
        'Claude 的旗艦模型，兼具高水準的智慧與合理的費用。',
    'An older generation of the flagship Claude Opus series of models.': '旗艦系列 Claude Opus 的較早一代模型。',
    'A fast and capable model, well suited to most everyday tasks.': '速度快且功能強大，適合處理大多數日常工作。',
    'An older generation of the fast and capable Claude Sonnet series of models.':
        '快速且功能強大的 Claude Sonnet 系列較早一代模型。',
    'A small and fast model for simple tasks, the cheapest of the Claude models.':
        '體積小、速度快，適合簡單工作，是 Claude 系列中費用最低的模型。',
}


class AnthropicDelegate(DisplayDelegate):
    def helpEvent(self, event, view, option, index):
        if event.type() == QEvent.Type.ToolTip and not index.data(Qt.ItemDataRole.ToolTipRole):
            from calibre.ai.anthropic.backend import builtin_models
            model = builtin_models().get(index.data(Qt.ItemDataRole.UserRole))
            if model and model.name == index.data() and (tip := CLAUDE_DESCRIPTIONS.get(model.description)):
                QToolTip.showText(event.globalPos(), tip, view)
                return True
        return super().helpEvent(event, view, option, index)


def install_story_tooltip(hooks):
    from calibre.ai import cyoa
    from calibre.gui2.cyoa import game
    original = game.quick_action_kind_name
    if original is not cyoa.quick_action_kind_name:
        return
    kind = cyoa.QuickActionKind
    labels = {kind.cautious: '謹慎', kind.bold: '大膽', kind.social: '交際', kind.investigate: '調查'}

    # 同一函式也用來組合故事內容，僅在滑鼠提示中補譯。
    def kind_name(kind):
        if kind in labels and sys._getframe(1).f_code is game.GameWidget.on_link_hovered.__code__:
            return labels[kind]
        return original(kind)

    game.quick_action_kind_name = kind_name
    hooks.append((game, 'quick_action_kind_name', original, kind_name))


def chapter_labels(turns):
    titles = {}
    for record in turns:
        titles.setdefault(record.chapter, record.turn.chapter_title)

    def label(index, text):
        row = index.row()
        if row in titles and not titles[row] and text == f'Chapter {row + 1}':
            return f'第 {row + 1} 章'
        return text

    return label


def gettext_for(module, text):
    if module in CONFIG_MODULES:
        return TEXT.get(text)


def error_hint(message, errors):
    # 僅提示固定字樣，模型名稱、服務回傳的原因與詳細資料留在原處。
    for source, translation in errors.items():
        start, placeholder, end = source.partition('{}')
        if message == source or (placeholder and message.startswith(start) and message.endswith(end)):
            return translation


def hint(watched, event):
    parent = watched.parentWidget()
    panel_type = getattr(sys.modules.get('calibre.gui2.dialogs.llm_book'), 'LLMPanel', None)
    if type(parent) is panel_type:
        if watched is parent.api_usage_label and parent.session_cost_currency == 'credits' and watched.text().endswith(' credits'):
            return '點數'
    elif type(parent) is getattr(sys.modules.get('calibre.gui2.chat_widget'), 'Browser', None):
        display = parent.parentWidget()
        panel = display.parentWidget()
        if (type(panel) is panel_type and display is panel.result_display and parent is display.browser
                and watched is parent.viewport() and display.current_message):
            # 一般回覆存於 blocks，只辨識 show_message 顯示的錯誤區塊。
            message = display.current_message.partition('<div style="color: red;">')[2].partition('</div>')[0]
            prefix = 'Talking to AI failed with error:'
            for title in (GUI_TEXT[prefix], prefix):
                if message.startswith(title + ' '):
                    return error_hint(message[len(title) + 1:], CHAT_ERRORS)
    elif type(parent) is getattr(sys.modules.get('calibre.gui2.dialogs.message_box'), 'MessageBox', None):
        cover_type = getattr(sys.modules.get('calibre.gui2.dialogs.llm_cover'), 'CoverCreateDialog', None)
        title = 'Cover generation failed'
        if watched is parent.msg and type(parent.parentWidget()) is cover_type and parent.windowTitle().endswith((GUI_TEXT[title], title)):
            source = 'Failed to generate the cover: {}'
            for prefix in (GUI_TEXT[source].format(''), source.format('')):
                if watched.text().startswith(prefix):
                    return error_hint(watched.text()[len(prefix):], COVER_ERRORS)


def translate_widget(widget, draw_combo, hooks):
    cls = type(widget)
    module = cls.__module__
    if module == 'calibre.gui2.cyoa.game' and cls.__name__ == 'GameWidget':
        install_story_tooltip(hooks)
    elif module == 'calibre.gui2.cyoa.read' and cls.__name__ == 'ReadStoryDialog':
        draw_combo(widget.chapters_list, chapter_labels(widget.state.turns))
    if module not in CONFIG_MODULES:
        return
    if cls.__name__ == 'SortLoc' and module == 'calibre.ai.open_router.config':
        draw_combo(widget, SORT)
    elif cls.__name__ == 'ConfigWidget':
        for name in ('model_strategy', 'image_quality_choice'):
            combo = getattr(widget, name, None)
            if isinstance(combo, QComboBox):
                translated = TOOLTIPS.get(combo.toolTip())
                if translated:
                    combo.setToolTip(translated)
        for name, choices in CHOICES.get(module.split('.')[2], {}).items():
            combo = getattr(widget, name, None)
            if isinstance(combo, QComboBox) and not combo.isEditable():
                if module == 'calibre.ai.anthropic.config' and name == 'model_choice':
                    draw_combo(combo, choices, AnthropicDelegate)
                else:
                    draw_combo(combo, choices)
