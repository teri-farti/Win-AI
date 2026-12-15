import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PyQt5.QtWidgets import QApplication
import win_ai


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_translation_keys_match(self):
        self.assertEqual(set(win_ai.TEXT["ru"]), set(win_ai.TEXT["en"]))

    def test_corrupt_preferences(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            path.write_text("{broken", encoding="utf-8")
            self.assertEqual(win_ai.load_preferences(path), {})

    def test_attachment_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "code.py"
            path.write_text("print('hello')", encoding="utf-8")
            self.assertIn("print('hello')", win_ai.attachment(path).text)
            path = Path(directory) / "archive.zip"
            path.write_bytes(b"abc")
            with self.assertRaisesRegex(ValueError, "unsupported"):
                win_ai.attachment(path)
            path = Path(directory) / "big.pdf"
            with path.open("wb") as stream:
                stream.truncate(16 * 1024 * 1024)
            with self.assertRaisesRegex(ValueError, "large"):
                win_ai.attachment(path)

    def test_sdk_request_and_redaction(self):
        with patch.object(win_ai.genai, "Client") as factory:
            client = factory.return_value.__enter__.return_value
            client.models.generate_content.return_value.text = "Hello"
            worker = win_ai.Request("secret", "test-model", [], "en")
            results, errors = [], []
            worker.result.connect(results.append)
            worker.failed.connect(errors.append)
            worker.run()
            self.assertEqual(results, ["Hello"])
            self.assertEqual(client.models.generate_content.call_args.kwargs["model"], "test-model")
            client.models.generate_content.side_effect = RuntimeError("invalid secret")
            worker.run()
            self.assertNotIn("secret", errors[0])

    def test_window_languages_and_safe_rendering(self):
        with patch.object(win_ai, "load_preferences", return_value={}), patch.dict(os.environ, {}, clear=True):
            window = win_ai.Window()
            self.assertEqual(window.windowTitle(), "Win-AI 2.0")
            self.assertFalse(window.key)
            window.language = "en"
            window.translate()
            self.assertEqual(window.settings.text(), "Settings")
            window.messages.append(("user", "<b>literal</b>"))
            window.render()
            self.assertIn("<b>literal</b>", window.chat.toPlainText())
            window.clear()
            self.assertEqual(window.history, [])
            dialog = win_ai.Settings(window)
            dialog.lang.setCurrentIndex(0)
            self.assertEqual(dialog.windowTitle(), "Настройки")
            dialog.close()
            window.close()

    def test_all_launchers_use_v2(self):
        import runpy
        for launcher in ["Win-AI.py", "Win-AI-v1.4.3.py", "Win-AI-v2.0.py"]:
            with patch.object(win_ai, "main", return_value=0) as main:
                with self.assertRaises(SystemExit):
                    runpy.run_path(launcher, run_name="__main__")
                main.assert_called_once()


if __name__ == "__main__":
    unittest.main()
