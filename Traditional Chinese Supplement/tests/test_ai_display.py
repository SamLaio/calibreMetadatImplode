import sys
import unittest
from copy import deepcopy
from datetime import UTC, datetime
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import ui
from calibre.ai import AICapabilities
from calibre.constants import numeric_version
from calibre.gui2 import Application
from calibre_plugins.traditional_chinese_supplement import ai_display
from qt.core import (QAbstractButton, QApplication, QCheckBox, QComboBox, QEvent, QHelpEvent, QKeySequence,
                     QLabel, QLineEdit, QPlainTextEdit, QPoint, QStyleOptionViewItem, Qt, QToolTip, QUrl)


def state(widget):
    return (
        widget.settings if hasattr(widget, 'settings') else (widget.model_id, widget.model_name),
        [(c.currentIndex(), c.currentData(), c.currentText(), [(c.itemText(i), c.itemData(i)) for i in range(c.count())])
         for c in widget.findChildren(QComboBox)],
        [(b.isChecked(), b.shortcut().toString()) for b in widget.findChildren(QAbstractButton)],
        [QKeySequence.mnemonic(label.text()) for label in widget.findChildren(QLabel) if label.buddy()],
        [(e.text(), e.isModified()) for e in widget.findChildren(QLineEdit)],
        [e.toPlainText() for e in widget.findChildren(QPlainTextEdit)],
    )


@unittest.skipUnless(numeric_version == (9, 21, 0), 'AI 設定頁以 calibre 9.21.0 驗證')
class DisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or Application([])

    def setUp(self):
        self.enterContext(patch('socket.socket.connect', side_effect=AssertionError('測試不可連線')))
        self.enterContext(patch('urllib.request.OpenerDirector.open', side_effect=OSError('離線測試')))
        self.tr = ui.TranslationFilter()
        self.addCleanup(self.tr.stop)

    def enable(self):
        with patch.object(ui, 'get_lang', return_value='zh_TW'):
            self.tr.start()

    def check_hint(self, widget, expected=None):
        with patch.object(QToolTip, 'showText') as show:
            event = QHelpEvent(QEvent.Type.ToolTip, QPoint(5, 5), QPoint(10, 10))
            self.app.sendEvent(widget, event)
            if expected:
                self.assertTrue(widget.isVisible())
                show.assert_called_once_with(event.globalPos(), expected, widget)
            else:
                show.assert_not_called()

    def test_book_errors_and_usage(self):
        from calibre.ai import ChatMessage, ChatResponse
        from calibre.ebooks.metadata.book.base import Metadata
        from calibre.gui2.dialogs.llm_book import LLMPanel
        self.enable()
        panel = LLMPanel([Metadata('credits')])
        panel.show()
        self.addCleanup(panel.close)
        panel.ai_provider_plugin = provider = Mock()
        provider.human_readable_model_name.return_value = 'Test AI'
        history = panel.conversation_history
        browser = panel.result_display.browser
        text = 'Talking to AI failed with error: No suitable Gemini models found'
        history.append(ChatMessage(text))
        for source, tip in ai_display.CHAT_ERRORS.items():
            msg = source.format('<secret>&')
            result = ChatResponse(exception=ValueError(msg), error_details='credits')
            provider.text_chat.return_value = [result]
            history.new_api_call()
            panel.do_api_call(history, panel.current_api_call_number, provider)
            provider.text_chat.assert_called_with([ChatMessage(text)], '')
            self.app.processEvents()
            original = browser.toPlainText()
            self.assertIn(msg, original)
            self.check_hint(browser.viewport(), tip)
            self.assertEqual((browser.toPlainText(), str(result.exception), result.error_details), (original, msg, 'credits'))
            self.assertNotIn('secret', tip)
            self.assertEqual(history.items, [ChatMessage(text)])
        self.assertEqual(len(ai_display.CHAT_ERRORS), 6)
        # 與錯誤字樣相同的提示詞與回答，均須可原樣傳送、顯示與複製。
        history.new_api_call()
        provider.text_chat.return_value = [ChatResponse(content=text, currency='credits', cost=0.125, has_metadata=True)]
        panel.do_api_call(history, panel.current_api_call_number, provider)
        self.app.processEvents()
        self.assertIn(text, browser.toPlainText())
        self.check_hint(browser.viewport())
        label = panel.api_usage_label
        original = label.text()
        self.check_hint(label, '點數')
        self.assertEqual((label.text(), panel.session_cost_currency, panel.session_cost), (original, 'credits', 0.125))
        self.assertEqual((history.currency, history.cost), ('credits', 0.125))
        self.assertEqual([m.query for m in history.items], [text, text])
        with patch('calibre.gui2.llm.qapplication_or_fail') as app:
            panel.copy_to_clipboard()
            self.assertIn(text, app().clipboard().setText.call_args.args[0])
        panel.on_response_from_ai(panel.current_api_call_number, result)
        self.check_hint(browser.viewport(), tip)
        self.tr.stop()
        self.check_hint(label)
        self.check_hint(browser.viewport())
        self.assertFalse(self.tr.failures)

    def test_cover_error_hints(self):
        from calibre.ai import ImageGenerationResult
        from calibre.ebooks.metadata.book.base import Metadata
        from calibre.gui2 import error_dialog
        from calibre.gui2.dialogs import llm_cover
        self.enable()
        cover = llm_cover.CoverCreateDialog(Metadata('credits'))
        cover.prompt_edit.setPlainText('Grok models cannot edit existing images')
        self.assertEqual(len(ai_display.COVER_ERRORS), 7)
        for source, tip in ai_display.COVER_ERRORS.items():
            msg = source.format('Free & Model')
            result = ImageGenerationResult(exception=ValueError(msg), error_details='credits')
            with patch.object(llm_cover, 'error_dialog') as show:
                cover.on_result(cover.current_call_number, result)
            box = error_dialog(*show.call_args.args, det_msg=show.call_args.kwargs['det_msg'])
            box.show()
            self.addCleanup(box.close)
            original = box.msg.text()
            self.check_hint(box.msg, tip)
            self.assertEqual((box.msg.text(), str(result.exception), result.error_details), (original, msg, 'credits'))
            with patch.object(QApplication, 'clipboard') as clipboard:
                box.copy_to_clipboard()
                copied = clipboard().setText.call_args.args[0]
                self.assertIn(msg, copied)
                self.assertIn('credits', copied)
            self.assertNotIn('Free', tip)
        self.assertEqual(cover.prompt_edit.toPlainText(), 'Grok models cannot edit existing images')
        other = error_dialog(None, box.windowTitle(), original)
        self.check_hint(other.msg)
        self.tr.stop()
        self.check_hint(box.msg)
        self.assertFalse(self.tr.failures)

    def test_provider_settings(self):
        self.assertIsNone(ai_display.gettext_for('calibre.ai.openai.backend', 'Free'))
        providers = [import_module(name) for name in sorted(ai_display.CONFIG_MODULES)]
        original = [mod._ for mod in providers]
        expected = [self.form(mod) for mod in providers]
        self.enable()
        for mod, values in zip(providers, expected):
            with self.subTest(provider=mod.__name__):
                self.assertEqual(self.form(mod), values)
        self.assertFalse(self.tr.failures)
        self.tr.stop()
        self.assertEqual([mod._ for mod in providers], original)

    def form(self, mod):
        name = mod.__name__.split('.')[2]
        w = mod.ConfigWidget()
        w.show()
        self.app.processEvents()
        if getattr(self.tr, 'active', False):
            if name == 'anthropic':
                self.assertEqual(w.api_url_edit.placeholderText(), '可不填。預設為 https://api.anthropic.com/v1')
                self.assertIn('模型選擇策略', w.model_strategy.toolTip())
                self.assertEqual((w.api_url_edit.text(), w.api_key_edit.text()), ('', ''))
            if name == 'openai':
                self.assertIn('產生圖片的品質', w.image_quality_choice.toolTip())
            for attr, choices in ai_display.CHOICES.get(name, {}).items():
                self.check_choices(getattr(w, attr), choices)
        result = [state(w)]
        with patch.object(mod, 'error_dialog') as error:
            self.assertFalse(w.validate())
            error.assert_called_once()
        if hasattr(w, 'api_url_edit'):
            w.api_url_edit.setText('https://example.invalid/v1')
        if hasattr(w, 'headers_edit'):
            w.headers_edit.setPlainText('X-Model: Free')
        for combo in w.findChildren(QComboBox):
            if combo.count() > 1:
                combo.setCurrentIndex(1)
        for box in w.findChildren(QCheckBox):
            box.toggle()
        result.append(state(w))
        if name in ('lm_studio', 'openai_compatible'):
            client = Mock()
            # 模型名稱刻意和介面原文重複。
            client.get_available_models.side_effect = [dict.fromkeys(('Free', 'Image generation', 'Model', 'High')), {}, ValueError('Free')]
            with patch.object(mod, 'plugin_for_name', return_value=SimpleNamespace(builtin_live_module=client)):
                for i in range(3):
                    w.refresh_models()
                    result.append(client.get_available_models.call_args)
                    if not i:
                        w.model_combo.setCurrentIndex(1)
                        w.model_combo.activated.emit(1)
                        self.assertIn('Free', w.model_status.toolTip())
                    result.append(state(w))
        if name == 'ollama':
            w.text_model_edit.setText('Free')
            with (patch.object(w, 'does_model_exist_locally', return_value=False) as lookup,
                  patch.object(w, 'available_models', return_value=['High']),
                  patch.object(mod, 'error_dialog') as warning):
                self.assertFalse(w.validate())
                self.assertIn('High', warning.call_args.kwargs['det_msg'])
                result.append(lookup.call_args)
        w.close()
        w.deleteLater()
        return result

    def check_choices(self, combo, choices):
        for code, (source, target) in choices.items():
            index = combo.findData(code)
            self.assertGreaterEqual(index, 0)
            option = QStyleOptionViewItem()
            combo.itemDelegate().initStyleOption(option, combo.model().index(index, 0))
            self.assertEqual((combo.itemText(index), option.text), (source, target))

    def test_anthropic_tooltips(self):
        from calibre.ai.anthropic import backend, config
        lookup = self.enterContext(patch.object(backend, 'get_available_models', return_value=backend.builtin_models()))
        widget = config.ConfigWidget()
        lookup.side_effect = AssertionError('提示不可查詢遠端模型')
        combo = widget.model_choice
        original = combo.itemDelegate()
        role = Qt.ItemDataRole.ToolTipRole

        def snapshot():
            return state(widget), [combo.itemData(i, role) for i in range(combo.count())], deepcopy(backend.builtin_models())

        before = snapshot()
        self.enable()
        event = QHelpEvent(QEvent.Type.ToolTip, QPoint(5, 5), QPoint(10, 10))
        tips = set()
        with patch.object(QToolTip, 'showText') as show:
            for i in range(1, combo.count()):
                index = combo.model().index(i, 0)
                self.assertTrue(combo.itemDelegate().helpEvent(event, combo.view(), QStyleOptionViewItem(), index))
                model = backend.builtin_models()[combo.itemData(i)]
                self.assertEqual(show.call_args.args[1], ai_display.CLAUDE_DESCRIPTIONS[model.description])
                tips.add(show.call_args.args[1])
            self.assertEqual(len(tips), 9)
            self.assertEqual(snapshot(), before)
            combo.setItemData(1, 'Free', role)
            show.reset_mock()
            combo.itemDelegate().helpEvent(event, combo.view(), QStyleOptionViewItem(), combo.model().index(1, 0))
            show.assert_not_called()
            self.assertEqual(combo.itemData(1, role), 'Free')
        self.tr.stop()
        self.assertIs(combo.itemDelegate(), original)

    def test_story_labels_leave_content_and_actions_unchanged(self):
        from calibre.ai import cyoa
        from calibre.gui2.cyoa import game, read
        player = cyoa.PlayerCharacter('Ada', 'Cautious', 'Social')
        world = cyoa.GeneratedWorld(title='Investigate', world_description='Cautious', characters=(player,))
        story = cyoa.start_game('a world', world)
        kinds = ('Cautious', 'Bold', 'Social', 'Investigate')
        actions = tuple(cyoa.QuickAction(k, cyoa.QuickActionKind(k.lower())) for k in kinds)
        for i in range(2):
            turn = cyoa.StoryTurn(narrative='Cautious', quick_actions=actions, scene_description='Bold',
                                  summary_update=cyoa.SummaryUpdate(current_situation='Social', character_updates=(),
                                                                   new_major_events=()),
                                  starts_new_chapter=bool(i), chapter_title='Chapter 2' if i else None)
            story.turns.append(cyoa.TurnRecord(player_input='', raw_response='', turn=turn,
                                               summary=cyoa.initial_summary(world, player), chapter=i))
        before = deepcopy(story)
        original = game.quick_action_kind_name
        content = [(game.quick_action_as_text(a), game.quick_action_kind_html(a)) for a in actions]
        self.enable()
        dialog = read.ReadStoryDialog(story)
        panel = game.GameWidget()
        panel.state = story
        dialog.show()
        panel.show()
        self.app.processEvents()
        view = dialog.chapters_list
        for i, expected in enumerate(('第 1 章', 'Chapter 2')):
            option = QStyleOptionViewItem()
            index = view.model().index(i, 0)
            view.itemDelegate().initStyleOption(option, index)
            self.assertEqual((index.data(), option.text), (f'Chapter {i + 1}', expected))
        with patch.object(QToolTip, 'showText') as show, patch.object(panel, 'take_action') as send:
            for i, expected in enumerate(('謹慎', '大膽', '交際', '調查')):
                url = QUrl(f'{game.QUICK_ACTION_SCHEME}:{i}')
                panel.on_link_hovered(url)
                self.assertIn(expected, show.call_args.args[1])
                self.assertIn(f'Ctrl+{i + 1}', show.call_args.args[1])
                panel.on_link_clicked(url)
                panel.on_link_clicked(url)
                self.assertEqual(panel.prompt_edit.toPlainText(), actions[i].text)
                self.assertEqual(send.call_count, i + 1)
        self.assertEqual(content, [(game.quick_action_as_text(a), game.quick_action_kind_html(a)) for a in actions])
        self.assertEqual(story, before)
        self.assertFalse(self.tr.failures)
        self.tr.stop()
        self.assertIs(game.quick_action_kind_name, original)
        dialog.close()
        panel.close()

    def test_model_details(self):
        self.enable()
        for name, image in (('open_router', False), ('venice', False), ('venice', True)):
            mod = import_module('calibre.ai.' + name + '.config')
            model = SimpleNamespace(
                id='Free', name='Image generation', slug='free', created=datetime(2025, 1, 2, tzinfo=UTC),
                pricing=SimpleNamespace(is_free=False, input_token=1, output_token=1, image=1, image_output=1, output_cost=1),
                is_moderated=False, context_length=8, description='High', offline=False, supports_reasoning=True,
                input_price=1, output_price=1, image_price=1, aspect_ratios=['1:1'], generates_images=image,
                capabilities=AICapabilities.text_to_text)
            fake = SimpleNamespace(get_available_models=lambda: {'Free': model})
            with patch.object(mod, 'backend', return_value=fake):
                chooser = mod.ChooseModel('Free', **({'for_text': not image} if name == 'venice' else {}))
                chooser.show()
                self.app.processEvents()
                if name == 'open_router':
                    self.check_choices(chooser.sorts[0], ai_display.SORT)
                self.assertEqual((chooser.model_id, chooser.model_name), ('Free', 'Image generation'))
                chooser.details.show_model_details(model)
                self.assertIn('Image generation', chooser.details.toPlainText())
                self.assertIn('識別碼： Free', chooser.details.toPlainText())
                if name == 'open_router':
                    model.pricing.is_free = True
                    chooser.details.show_model_details(model)
                    self.assertIn('免費', chooser.details.toPlainText())
                    self.assertEqual(chooser.model_id, 'Free')
                chooser.search.setText('zzzzz')
                self.assertEqual(chooser.counts.text(), '顯示 0 個模型，共 1 個')
                chooser.close()
                chooser.deleteLater()
        self.assertFalse(self.tr.failures)


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(DisplayTests))
    raise SystemExit(not result.wasSuccessful())
