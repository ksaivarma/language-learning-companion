# Language Learning Companion (PY-015)

A beginner-friendly Python vocabulary trainer built with Streamlit.

## Features
- Add words with meanings, languages, and categories
- Gemini AI generates two example sentences and a memory tip
- Spaced-repetition quiz; missed words return sooner
- Daily goal, streak, and progress charts
- JSON storage
- Pronunciation playback with gTTS

## 1. Install Python
Install Python 3.10 or newer. During installation on Windows, select **Add Python to PATH**.

## 2. Open the project in VS Code
1. Extract this folder.
2. Open VS Code.
3. Select File > Open Folder.
4. Choose `language_learning_companion`.

## 3. Create and activate a virtual environment

Open Terminal in VS Code:

### Windows PowerShell
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:
```cmd
.venv\Scripts\activate.bat
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 4. Install packages
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Run the app
```bash
streamlit run app.py
```
A browser tab will open. If it does not, open the local URL printed in the terminal (usually http://localhost:8501).

## 6. Enable Gemini AI (optional but required for AI generation)
1. Create an API key in Google AI Studio: https://aistudio.google.com/app/apikey
2. Copy `.env.example` and rename the copy to `.env`.
3. Open `.env` and replace `PASTE_YOUR_GEMINI_API_KEY_HERE` with your own key.
4. Stop and restart Streamlit.

Do not share your API key or upload `.env` to GitHub. The app's other features work without a Gemini key.

## How to use
1. Open **Add Vocabulary** and enter a word, meaning, language, and category.
2. In the same page, select a saved word and choose **Generate with Gemini**.
3. Open **My Words** to search, listen to pronunciation, or delete a word.
4. Open **Practice Quiz** and start a quiz.
5. Open **Progress** to view your daily activity, streak, and accuracy.

## Data storage
Words and progress are stored in `data/words.json` on your computer. Keep a backup of this file if you want to preserve your vocabulary.
