"""Win-AI 2.0 — bilingual Gemini desktop assistant."""
import json
import os
import sys
from pathlib import Path

from google import genai
from google.genai import types
from PyQt5.QtCore import Qt, QThread, QTimer, pyqtSignal, QBuffer, QIODevice, QEvent
from PyQt5.QtGui import QIcon, QFont, QTextCursor
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextBrowser, QTextEdit, QComboBox, QLineEdit, QDialog, QFormLayout,
    QDialogButtonBox, QFileDialog, QMessageBox, QCheckBox,
)

VERSION = "2.0.0"
DISPLAY_VERSION = "2.0"
DEFAULT_MODEL = "gemini-3.8-flash"
DATA_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "Win-AI"
TEXT = {
    "ru": {
        "subtitle": "Ваш помощник на базе Gemini", "new": "Новый чат",
        "settings": "Настройки", "send": "Отправить ↑", "file": "+ Файл",
        "screen": "Снимок экрана", "voice": "Микрофон", "placeholder": "Спросите что-нибудь…",
        "hint": "Enter — отправить · Shift+Enter — новая строка", "ready": "Готово",
        "thinking": "Gemini думает…", "welcome": "Чем помочь?",
        "intro": "Задайте вопрос, прикрепите файл или сделайте снимок экрана.",
        "you": "Вы", "error": "Ошибка", "key": "API-ключ", "model": "Модель",
        "language": "Язык интерфейса", "save": "Сохранить", "cancel": "Отмена",
        "remember": "Сохранить ключ на этом компьютере (открытый текст)",
        "key_help": "Получить ключ в Google AI Studio", "missing": "Добавьте API-ключ в настройках.",
        "remove": "Убрать вложение ×", "analyze": "Проанализируй вложение.",
        "large": "Максимальный размер файла — 15 МБ.", "unsupported": "Выберите текст, PDF, PNG, JPEG или WebP.",
        "empty": "Модель не вернула текст. Возможно, запрос заблокирован.",
        "busy_close": "Дождитесь завершения запроса или записи перед закрытием.",
        "listening": "Слушаю… (до 15 секунд)", "mic_missing": "Для микрофона установите SpeechRecognition и PyAudio.",
        "failure": "Запрос не выполнен. Проверьте ключ, модель, квоту и подключение.",
        "storage": "Не удалось сохранить настройки.", "pin": "Поверх окон",
    },
    "en": {
        "subtitle": "Your Gemini assistant", "new": "New chat", "settings": "Settings",
        "send": "Send ↑", "file": "+ File", "screen": "Screenshot", "voice": "Microphone",
        "placeholder": "Ask anything…", "hint": "Enter to send · Shift+Enter for a new line",
        "ready": "Ready", "thinking": "Gemini is thinking…", "welcome": "How can I help?",
        "intro": "Ask a question, attach a file or capture your screen.", "you": "You",
        "error": "Error", "key": "API key", "model": "Model", "language": "Interface language",
        "save": "Save", "cancel": "Cancel", "remember": "Save key on this computer (plain text)",
        "key_help": "Get a key in Google AI Studio", "missing": "Add an API key in Settings.",
        "remove": "Remove attachment ×", "analyze": "Analyze the attachment.",
        "large": "Maximum file size is 15 MB.", "unsupported": "Choose text, PDF, PNG, JPEG or WebP.",
        "empty": "The model returned no text. The request may have been blocked.",
        "busy_close": "Wait for the request or recording to finish before closing.",
        "listening": "Listening… (up to 15 seconds)", "mic_missing": "Install SpeechRecognition and PyAudio to use the microphone.",
        "failure": "Request failed. Check your key, model, quota and connection.",
        "storage": "Could not save settings.", "pin": "Always on top",
    },
}

STYLE = """
QWidget { background: #19171f; color: #eeeaf5; font-family: 'Segoe UI'; font-size: 14px; }
QLabel#brand { font-size: 24px; font-weight: 700; }
QLabel#muted { color: #a79db7; font-size: 12px; }
QTextBrowser { background: #211e29; border: 1px solid #383041; border-radius: 16px; padding: 18px; font-size: 15px; }
QTextEdit, QLineEdit, QComboBox { background: #292431; border: 1px solid #44394f; border-radius: 10px; padding: 10px; selection-background-color: #8046c8; }
QTextEdit:focus, QLineEdit:focus { border-color: #ab73ef; }
QPushButton { background: #302939; border: 1px solid #483b55; border-radius: 10px; padding: 10px 16px; }
QPushButton:hover { background: #45344f; border-color: #a474d8; }
QPushButton#primary { background: #8a42d4; border-color: #a468df; font-weight: 600; }
QPushButton#primary:hover { background: #9c55e4; }
QPushButton:disabled { color: #786e85; background: #27222e; border-color: #322c3b; }
QComboBox QAbstractItemView { background: #292431; selection-background-color: #8046c8; }
QCheckBox { spacing: 8px; }
QScrollBar:vertical { width: 10px; background: #211e29; }
QScrollBar::handle:vertical { background: #51425f; border-radius: 5px; min-height: 30px; }
"""


def load_preferences(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def attachment(path):
    """Validate before reading; only advertise formats this client supports."""
    if path.stat().st_size > 15 * 1024 * 1024:
        raise ValueError("large")
    suffix = path.suffix.lower()
    binary = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg",
              ".jpeg": "image/jpeg", ".webp": "image/webp"}
    text = {".txt", ".md", ".py", ".json", ".csv", ".js", ".ts", ".html", ".css", ".xml", ".log", ".yaml", ".yml"}
    if suffix in binary:
        return types.Part.from_bytes(data=path.read_bytes(), mime_type=binary[suffix])
    if suffix in text:
        return types.Part.from_text(text=f"File: {path.name}\n{path.read_text(encoding='utf-8-sig')}")
    raise ValueError("unsupported")


class Request(QThread):
    result = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, key, model, contents, language):
        super().__init__()
        self.key, self.model, self.contents, self.language = key, model, contents, language

    def run(self):
        try:
            with genai.Client(api_key=self.key, http_options=types.HttpOptions(timeout=60000)) as client:
                response = client.models.generate_content(
                    model=self.model, contents=self.contents,
                    config=types.GenerateContentConfig(system_instruction=(
                        "Отвечай на русском языке." if self.language == "ru" else "Answer in English.")),
                )
                self.result.emit(response.text or "")
        except Exception as error:
            # Never include credentials in a UI error.
            self.failed.emit(str(error).replace(self.key, "[redacted]"))


class Dictation(QThread):
    result = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, language):
        super().__init__()
        self.language = language

    def run(self):
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
            self.result.emit(recognizer.recognize_google(audio, language=self.language))
        except Exception as error:
            self.failed.emit(str(error))


class Settings(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.setMinimumWidth(500)
        self.form = QFormLayout(self)
        self.lang = QComboBox()
        self.lang.addItem("Русский", "ru")
        self.lang.addItem("English", "en")
        self.lang.setCurrentIndex(0 if window.language == "ru" else 1)
        self.key = QLineEdit(window.key)
        self.key.setEchoMode(QLineEdit.Password)
        self.model = QLineEdit(window.model)
        self.remember = QCheckBox()
        self.remember.setChecked(window.preferences.get("remember_key", False))
        self.labels = [QLabel() for _ in range(3)]
        for label, field in zip(self.labels, [self.lang, self.key, self.model]):
            self.form.addRow(label, field)
        self.form.addRow(self.remember)
        self.link = QLabel()
        self.link.setOpenExternalLinks(True)
        self.form.addRow(self.link)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.form.addRow(self.buttons)
        self.lang.currentIndexChanged.connect(self.translate)
        self.translate()

    def translate(self):
        t = TEXT[self.lang.currentData()]
        self.setWindowTitle(t["settings"])
        for label, key in zip(self.labels, ["language", "key", "model"]):
            label.setText(t[key])
        self.remember.setText(t["remember"])
        self.link.setText(f'<a style="color:#bc8df5" href="https://aistudio.google.com/apikey">{t["key_help"]}</a>')
        self.buttons.button(QDialogButtonBox.Save).setText(t["save"])
        self.buttons.button(QDialogButtonBox.Cancel).setText(t["cancel"])


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.preferences = load_preferences(DATA_DIR / "settings.json")
        self.language = self.preferences.get("language", "ru")
        if self.language not in TEXT:
            self.language = "ru"
        self.key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or self.preferences.get("api_key", "")
        self.model = self.preferences.get("model") or DEFAULT_MODEL
        self.history, self.messages = [], []
        self.pending = None
        self.busy = False
        self.worker = self.audio = None
        self.setWindowTitle(f"Win-AI {DISPLAY_VERSION}")
        self.setWindowIcon(QIcon(str(Path(__file__).with_name("images.ico"))))
        self.resize(900, 720)
        self.setMinimumSize(720, 560)
        self.setStyleSheet(STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)
        header = QHBoxLayout()
        brand = QVBoxLayout()
        title = QLabel(f"Win-AI <span style='color:#b37bea'>{DISPLAY_VERSION}</span>")
        title.setObjectName("brand")
        brand.addWidget(title)
        self.subtitle = QLabel()
        self.subtitle.setObjectName("muted")
        brand.addWidget(self.subtitle)
        header.addLayout(brand)
        header.addStretch()
        self.new = QPushButton()
        self.new.clicked.connect(self.clear)
        self.settings = QPushButton()
        self.settings.clicked.connect(self.configure)
        header.addWidget(self.new)
        header.addWidget(self.settings)
        layout.addLayout(header)
        self.chat = QTextBrowser()
        self.chat.setOpenExternalLinks(False)
        layout.addWidget(self.chat, 1)
        self.attached = QPushButton()
        self.attached.clicked.connect(self.remove_attachment)
        self.attached.hide()
        layout.addWidget(self.attached)
        self.input = QTextEdit()
        self.input.setFixedHeight(100)
        self.input.installEventFilter(self)
        layout.addWidget(self.input)
        actions = QHBoxLayout()
        self.file = QPushButton()
        self.file.clicked.connect(self.select_file)
        self.screen = QPushButton()
        self.screen.clicked.connect(self.screenshot)
        self.voice = QPushButton()
        self.voice.clicked.connect(self.dictate)
        for button in [self.file, self.screen, self.voice]:
            actions.addWidget(button)
        actions.addStretch()
        self.send = QPushButton()
        self.send.setObjectName("primary")
        self.send.clicked.connect(self.submit)
        actions.addWidget(self.send)
        layout.addLayout(actions)
        footer = QHBoxLayout()
        self.status = QLabel()
        self.status.setObjectName("muted")
        self.pin = QCheckBox()
        self.pin.toggled.connect(self.pin_window)
        footer.addWidget(self.status, 1)
        footer.addWidget(self.pin)
        layout.addLayout(footer)
        self.translate()

    def t(self, key):
        return TEXT[self.language][key]

    def translate(self):
        for widget, key in [(self.subtitle, "subtitle"), (self.new, "new"), (self.settings, "settings"),
                            (self.file, "file"), (self.screen, "screen"), (self.voice, "voice"),
                            (self.send, "send"), (self.pin, "pin")]:
            widget.setText(self.t(key))
        self.input.setPlaceholderText(self.t("placeholder"))
        self.input.setToolTip(self.t("hint"))
        self.status.setText(f'{self.model} · {self.t("ready") if self.key else self.t("missing")}')
        self.render()

    def render(self):
        self.chat.clear()
        if not self.messages:
            self.chat.setPlainText(f'{self.t("welcome")}\n\n{self.t("intro")}')
        for role, message in self.messages:
            cursor = self.chat.textCursor()
            cursor.movePosition(QTextCursor.End)
            cursor.insertText(f'\n{self.t("you") if role == "user" else "Win-AI"}\n')
            cursor.insertText(message + "\n")
        self.chat.moveCursor(QTextCursor.End)

    def configure(self):
        dialog = Settings(self)
        if dialog.exec_() == QDialog.Accepted:
            self.key = dialog.key.text().strip()
            self.model = dialog.model.text().strip() or DEFAULT_MODEL
            self.language = dialog.lang.currentData()
            self.preferences = {"language": self.language, "model": self.model,
                                "remember_key": dialog.remember.isChecked()}
            if dialog.remember.isChecked():
                self.preferences["api_key"] = self.key
            try:
                DATA_DIR.mkdir(parents=True, exist_ok=True)
                temporary = DATA_DIR / "settings.tmp"
                temporary.write_text(json.dumps(self.preferences, ensure_ascii=False, indent=2), encoding="utf-8")
                temporary.replace(DATA_DIR / "settings.json")
            except OSError:
                QMessageBox.warning(self, self.t("error"), self.t("storage"))
            self.translate()

    def clear(self):
        self.history.clear()
        self.messages.clear()
        self.remove_attachment()
        self.render()

    def remove_attachment(self):
        self.pending = None
        self.attached.hide()

    def attach(self, name, part):
        self.pending = part
        self.attached.setText(f'{name} · {self.t("remove")}')
        self.attached.show()

    def select_file(self):
        name, _ = QFileDialog.getOpenFileName(self, self.t("file"), "", "Files (*.txt *.md *.py *.json *.csv *.js *.ts *.html *.css *.xml *.log *.yaml *.yml *.pdf *.png *.jpg *.jpeg *.webp)")
        if name:
            try:
                self.attach(Path(name).name, attachment(Path(name)))
            except (OSError, ValueError) as error:
                message = self.t(str(error)) if str(error) in TEXT[self.language] else str(error)
                QMessageBox.warning(self, self.t("error"), message)

    def screenshot(self):
        self.hide()
        QTimer.singleShot(350, self.capture)

    def capture(self):
        try:
            screen = QApplication.primaryScreen()
            pixmap = screen.grabWindow(0)
            buffer = QBuffer()
            buffer.open(QIODevice.WriteOnly)
            if not pixmap.save(buffer, "PNG"):
                raise RuntimeError(self.t("error"))
            self.attach(self.t("screen"), types.Part.from_bytes(data=bytes(buffer.data()), mime_type="image/png"))
        except Exception as error:
            QMessageBox.warning(self, self.t("error"), str(error))
        finally:
            self.show()

    def set_busy(self, busy):
        self.busy = busy
        for widget in [self.send, self.file, self.screen, self.voice, self.new, self.settings, self.attached]:
            widget.setEnabled(not busy)
        self.status.setText(self.t("thinking") if busy else f'{self.model} · {self.t("ready")}')

    def submit(self):
        if self.busy:
            return
        if not self.key:
            self.configure()
            return
        text = self.input.toPlainText().strip()
        if not text and self.pending is None:
            return
        text = text or self.t("analyze")
        parts = [types.Part.from_text(text=text)]
        if self.pending is not None:
            parts.append(self.pending)
        self.turn = types.Content(role="user", parts=parts)
        self.messages.append(("user", text))
        self.render()
        self.input.clear()
        self.remove_attachment()
        self.set_busy(True)
        self.worker = Request(self.key, self.model, self.history + [self.turn], self.language)
        self.worker.result.connect(self.received)
        self.worker.failed.connect(self.failed)
        self.worker.finished.connect(lambda: self.set_busy(False))
        self.worker.start()

    def received(self, text):
        if text:
            self.history.extend([self.turn, types.Content(role="model", parts=[types.Part.from_text(text=text)])])
        self.messages.append(("model", text or self.t("empty")))
        self.render()

    def failed(self, detail):
        self.messages.append(("model", f'{self.t("failure")}\n{detail}'))
        self.render()

    def dictate(self):
        try:
            import speech_recognition
            import pyaudio
        except ImportError:
            QMessageBox.information(self, self.t("voice"), self.t("mic_missing"))
            return
        self.set_busy(True)
        self.status.setText(self.t("listening"))
        self.audio = Dictation("ru-RU" if self.language == "ru" else "en-US")
        self.audio.result.connect(self.input.insertPlainText)
        self.audio.failed.connect(lambda detail: QMessageBox.warning(self, self.t("error"), detail))
        self.audio.finished.connect(lambda: self.set_busy(False))
        self.audio.start()

    def pin_window(self, checked):
        self.setWindowFlag(Qt.WindowStaysOnTopHint, checked)
        self.show()

    def eventFilter(self, obj, event):
        if obj is self.input and event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Return, Qt.Key_Enter) and not event.modifiers() & (Qt.ShiftModifier | Qt.ControlModifier):
                self.submit()
                return True
        return super().eventFilter(obj, event)

    def closeEvent(self, event):
        if self.busy:
            event.ignore()
            self.status.setText(self.t("busy_close"))
        else:
            event.accept()


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    app = QApplication(sys.argv)
    app.setApplicationName("Win-AI")
    app.setApplicationVersion(VERSION)
    app.setFont(QFont("Segoe UI", 10))
    window = Window()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
