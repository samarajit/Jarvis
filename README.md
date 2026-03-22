# 🤖 JARVIS — Voice-Controlled AI Assistant

> Built with Python + Gemini AI. No cloud server. Runs fully on your machine.

---

## ⚡ Setup (5 minutes)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

> **Windows mic issue?** If PyAudio fails:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```

### 2. Get a free Gemini API key
- Go to **https://aistudio.google.com**
- Click "Get API Key" → Create → Copy it

### 3. Add your key
Open `config.py` and replace:
```python
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"
```
with your actual key.

### 4. Run JARVIS
```bash
# Voice mode (needs microphone)
python jarvis.py

# Text mode (no mic needed — great for testing)
python jarvis.py --text
```

---

## 🗣️ What You Can Say

| Command | What Happens |
|---|---|
| `Jarvis, what time is it?` | Tells current time |
| `Jarvis, open YouTube` | Opens YouTube |
| `Jarvis, search YouTube for Python tutorials` | Searches YouTube |
| `Jarvis, Google quantum computing` | Googles it |
| `Jarvis, open GitHub` | Opens GitHub |
| `Jarvis, open Stack Overflow` | Opens SO |
| `Jarvis, open notepad` | Launches app |
| `Jarvis, create file notes` | Creates notes.txt |
| `Jarvis, tell me a joke` | Programmer joke |
| `Jarvis, system info` | Shows system details |
| `Jarvis, clear memory` | Resets conversation |
| `Jarvis, [anything else]` | Answered by Gemini AI |

---

## ⚙️ Customise

All settings are in `config.py`:
- Change **your name**, JARVIS's **voice**, **speech speed**
- Add custom **app paths** under `APPS`
- Tweak the **AI personality** via `SYSTEM_PROMPT`

---

## 📁 File Structure

```
jarvis/
├── jarvis.py        ← Run this
├── config.py        ← All settings here
├── brain.py         ← Gemini AI + memory
├── voice.py         ← Microphone + TTS
├── actions.py       ← System controls
└── requirements.txt
```

---

## 🚀 Future Upgrades
- Face recognition login
- GUI (Iron Man-style overlay)
- Remember things across sessions
- Email / Calendar integration
- Custom wake word training
