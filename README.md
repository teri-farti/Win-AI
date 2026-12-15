# Win‑AI - Simple Gemini Interface for Windows

![Version 2.0](https://img.shields.io/badge/Version-2.0-8A42D4?style=flat)
![Python 3.12](https://img.shields.io/badge/Python%203.12-3776AB?style=flat&logo=python&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=flat&logo=googlegemini&logoColor=white)
![PyQt5](https://img.shields.io/badge/PyQt5-41CD52?style=flat&logo=qt&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=flat&logo=windows&logoColor=white)
![Single EXE](https://img.shields.io/badge/Single%20EXE-239120?style=flat)

**Win‑AI** is a lightweight Windows desktop application that provides a simple interface for interacting with **Google Gemini**. The program is built as a single executable file and allows users to:

- Take screenshots
- Record audio and transcribe speech
- Send text prompts and supported files
- Receive responses from Gemini in a clean interface

The application is designed as a minimal tool for quick access to AI features without using a browser.

[Download Win‑AI 2.0](https://github.com/teri-farti/Win-AI/releases/tag/v2.0.0) · [Русская инструкция](#русская-инструкция)

---

## Features

- **Text Prompt Support:** Fast and clean interaction with Gemini, with conversation context
- **Screenshot Capture:** Capture the primary screen and review the attachment before sending
- **Audio Recording & Speech Recognition:** Dictate a phrase and review the recognized text before sending
- **Multimodal Requests:** Combine text with screenshots, images or PDF files; voice input is transcribed to text
- **RU / EN Interface:** Switch between Russian and English in Settings without restarting
- **Modern GUI:** Responsive **PyQt5** interface with the familiar dark theme and purple accents
- **Current Gemini SDK:** Official **google-genai** client with an editable model ID and request timeout
- **Portable Distribution:** A single standalone `.exe` with optional always-on-top mode

---

## Technologies Used

![Python 3.12](https://img.shields.io/badge/Python%203.12-3776AB?style=flat&logo=python&logoColor=white)
![PyCharm](https://img.shields.io/badge/PyCharm-000000?style=flat&logo=pycharm&logoColor=white)
![PyQt5](https://img.shields.io/badge/PyQt5-41CD52?style=flat&logo=qt&logoColor=white)
![Google GenAI](https://img.shields.io/badge/google.genai-8E75B2?style=flat&logo=googlegemini&logoColor=white)
![SpeechRecognition](https://img.shields.io/badge/SpeechRecognition-3776AB?style=flat&logo=python&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=flat&logo=windows&logoColor=white)

| Component | Purpose |
| :--- | :--- |
| **Python 3.12** | Core language |
| **PyCharm** | Development environment |
| **PyQt5** | Graphical user interface |
| **google-genai** | Gemini API integration |
| **SpeechRecognition / PyAudio** | Speech recognition and microphone capture |
| **PyInstaller** | Standalone Windows executable |

---

## Installation and Launch

1. Download **Win-AI-2.0.exe** from [Releases](https://github.com/teri-farti/Win-AI/releases/tag/v2.0.0).
2. Save the executable in a folder of your choice. No installer or separate Python installation is required.
3. Launch `Win-AI-2.0.exe`.
4. Open **Settings**, enter your Google API key, select your language and a model available to your account.

After entering the key, the application is ready to use. Internet access and Gemini API availability in your region are required. Model access and quotas depend on your Google account.

### Controls and supported files

- **Enter** sends a message; **Shift+Enter** or **Ctrl+Enter** inserts a new line.
- **File** attaches UTF-8 text/code, PDF, PNG, JPEG or WebP, up to **15 MB**. Office documents and archives are unsupported.
- **Screenshot** hides the window and captures the primary screen. Click **Send** to submit it.
- **Microphone** records a single phrase for up to 15 seconds and inserts the transcription into the input. Google Speech Recognition requires internet access.
- **New chat** clears the conversation and model context.
- **Always on top** keeps the window above other applications.

---

## API Key

**Win‑AI** requires a [Google AI Studio](https://aistudio.google.com/apikey) API key. Enter it in **Settings** inside the application.

You can also use `GEMINI_API_KEY` or `GOOGLE_API_KEY` environment variables; this application checks `GEMINI_API_KEY` first. The model ID is editable in Settings. Use a model available to your key.

Settings are stored in `%APPDATA%\Win-AI\settings.json`. Saving the key as plain text is **opt-in**. Conversation history and attachments stay in memory until closing. Submitted messages, files and screenshots are sent to Google; dictation audio goes to Google Speech Recognition. Legacy `settings.json` beside the application is not imported and may contain a previously saved key.

If a request fails, check your key, model ID, quota, region and network connection. The error appears in the chat.

---

## Run from Source

Requires **Python 3.12+** on Windows:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-audio.txt
.\.venv\Scripts\python.exe Win-AI-v2.0.py
```

For a minimal installation without microphone support, install `requirements.txt` instead. All Python launchers open version **2.0**; `Win-AI-v1.4.3.py` is retained as a compatibility entry point.

### Build a single EXE

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm Win-AI.spec
```

The result is `dist/Win-AI.exe`. Install `requirements-audio.txt` before building to include microphone support.

### Tests

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

SDK reference: [Google Gen AI Python documentation](https://googleapis.github.io/python-genai/). License: [GPL-3.0](LICENSE).

---

## Русская инструкция

**Win‑AI 2.0** — настольный клиент Gemini с тёмным интерфейсом и фиолетовыми акцентами, переводом RU/EN, контекстом беседы, файлами, снимками экрана и голосовым вводом.

1. Скачайте **Win-AI-2.0.exe** из [релиза 2.0](https://github.com/teri-farti/Win-AI/releases/tag/v2.0.0). Установка Python не нужна.
2. Запустите файл, откройте **Настройки**, укажите [API-ключ](https://aistudio.google.com/apikey), язык и доступную вам модель Gemini.
3. Введите вопрос и нажмите **Enter**. **Shift+Enter** добавляет строку.
4. Кнопки **Файл** и **Снимок экрана** прикрепляют вложение перед отправкой. Поддерживаются UTF-8 текст/код, PDF, PNG, JPEG и WebP до **15 МБ**.
5. **Микрофон** распознаёт одну фразу до 15 секунд и вставляет текст для проверки. Для отправки нажмите **Отправить**.

Настройки находятся в `%APPDATA%\Win-AI\settings.json`. Сохранение ключа открытым текстом включается отдельным флажком. История хранится только до закрытия приложения. Отправленные запросы и вложения обрабатывает Google Gemini, голос — Google Speech Recognition. Доступность API зависит от региона, модели и квоты аккаунта. При ошибке проверьте ключ, модель и подключение.

Для запуска из исходников и сборки EXE используйте команды выше. В старом файле запуска `Win-AI-v1.4.3.py` также открывается **2.0**.

---

## Support my projects

If you want to support the development, here are my crypto addresses:

![EVM](https://img.shields.io/badge/EVM%20(ETH%20%7C%20USDT%20%7C%20BNB%20%7C%20MATIC)-627EEA?style=flat&logo=ethereum&logoColor=white)<br />
`0x7a6D3A943fb0b83aeF9adfA01899a175daecbBBF`

![Solana](https://img.shields.io/badge/Solana%20(SOL)-9945FF?style=flat&logo=solana&logoColor=white)<br />
`3CAUvQYbE4kKQvaVErHvxBMPCxvvRYsYt4FpvdUZsYTq`

![TON](https://img.shields.io/badge/TON-0098EA?style=flat&logo=ton&logoColor=white)<br />
`UQDogqc3a9oA5nD5PUSBtkTqkOVMgHwLx5zGIYFQosZ68SBQ`

![TRON](https://img.shields.io/badge/TRON%20(TRC20)-EF0027?style=flat&logo=tron&logoColor=white)<br />
`TM8YHpAs9HUFF6MAPvukdUxqax233nRBQZ`

![Stellar](https://img.shields.io/badge/Stellar%20(XLM)-000000?style=flat&logo=stellar&logoColor=white)<br />
`GAQJG6576Q6OR3HPB6JDFN4K7VF4QH5YBLM6MXKZEEWKLNO6LJ72BQAZ`

![Bitcoin](https://img.shields.io/badge/Bitcoin%20(BTC)-F7931A?style=flat&logo=bitcoin&logoColor=white)<br />
`bc1qvu9vu6s9snfs5n7cytf2hqhkasg9qamwcyumpq`

---

## Developer

**teri-farti — tf_game**

[![Website](https://img.shields.io/badge/Website-000000?style=flat&logo=googlechrome&logoColor=white)](https://teri-farti.github.io/tf_game_page/)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/teri-farti)
