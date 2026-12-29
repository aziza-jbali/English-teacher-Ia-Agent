# JARVIS, a spoken English tutor

JARVIS listens to you, answers aloud and corrects your English. Your words, mistakes and reviews are saved on your computer in `learner_memory.db`.

You need Python 3.11, Google Chrome, a microphone and about 3 GB of free disk space.

## Windows, in VS Code

Open the project folder (**File → Open Folder**), then a terminal (**Terminal → New Terminal**).

### 1. Get the latest version

```powershell
git status
git switch main
git pull
```

If `git status` lists code files you changed, commit them on your own branch first. If you don't have the project yet, clone it:

```powershell
git clone https://github.com/aziza-jbali/English-teacher-Ia-Agent.git
```

### 2. Install (first time only)

```powershell
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m scripts.download_voice
```

The last command downloads the voice, about 350 MB. Don't use the old `.venv` and `.new_venv` folders.

### 3. Add your keys

Create a file named `.env` in the project folder. Never put it on GitHub.

```
GEMINI_API_KEY=your key
GROQ_API_KEY=your key
MONGODB_URI=only needed to store lesson files
```

### 4. Start JARVIS

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py --server.fileWatcherType none
```

Open http://localhost:8501 in Chrome and allow the microphone. JARVIS starts listening straight away, so just talk. Everything else is in **Menu**. To stop him, press `Ctrl+C` in the terminal.

The two-clap launcher (`start_clap_listener.bat`) still uses the old `.new_venv` folder, so start JARVIS with the command above.

## Linux

```bash
python3.11 -m venv venv
venv/bin/pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
venv/bin/python -m scripts.download_voice
venv/bin/streamlit run app.py --server.fileWatcherType none
```

Create `.env` as shown above before you start.

## Privacy

The microphone is on while the page is open. What it hears is sent to Groq to be turned into text, and your messages are sent to Groq and Google Gemini. Close the tab when you finish.

## Problems

| Problem | Solution |
|---|---|
| `py` is not recognised, or Python 3.11 is not found | Install Python 3.11 from python.org, then open a new terminal |
| `GEMINI_API_KEY not found` or `GROQ_API_KEY not found` | `.env` is missing, incomplete or in the wrong folder |
| `No module named ...` | Run the `pip install` command again |
| The voice sounds robotic | Run the `scripts.download_voice` command again |
| JARVIS doesn't hear you | Click the icon to the left of the address in Chrome and allow the microphone |

The Windows steps have not been tested on a Windows computer yet. Please report any error you see.

Developers: see [CLAUDE.md](CLAUDE.md) for the architecture and [handoff.md](handoff.md) for the current state.
