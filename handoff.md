# Handoff: JARVIS English tutor (2026-12-29)

For the next developer or AI session. Read [CLAUDE.md](CLAUDE.md) for setup, commands and architecture; this file covers what happened and what is left.

## 1) Objective

Turn the cloned Streamlit tutor into a reliable voice conversation partner for a beginner learner of English (A1-A2):

- Hands-free spoken conversation, with no record button.
- Fast replies, using free AI services only.
- A cool, funny tutor who speaks at a human pace a beginner can follow.
- A clean project: clear structure, no unused files, no known crashes.

## 2) Current status

**The app works.** Start it from the project root with `streamlit run app.py`.

- **Git:** the work is on the branch `restructure`. `main` still matches `origin/main` (`441362a9`). `origin` belongs to aziza-jbali. On 2026-12-29 the user approved pushing this branch there, and it was pushed; `main` was not touched. Pushing needs a classic token with the `repo` scope: a fine-grained token is refused (403) on a repository owned by another person. Ask before pushing again.
- **Python environment:** `venv/` in the project root (Python 3.11, CPU build of torch). It is not in git.
- **Database:** `learner_memory.db` is the only copy left and holds real data. It is tracked in git but changes on every run, so it was left out of the commit on purpose.

| Check | Result |
|---|---|
| Page test in Chrome with fake AI replies (2026-12-29) | 32 of 32 pass, including a whole conversation without a click, the menu, mood colour, correction line, lesson and resend after an error |
| Slow / Normal / Fast voice | all pass: about 112 / 126 / 161 words per minute |
| `test_memory`, `test_memory_full`, `test_vocabulary_timeline`, `test_lessons` (2026-12-29) | all pass |
| Old and new code compared after the restructure | 55 AI requests and 17 replies identical |
| Three spoken turns with real AI, using generated speech | pass; text 5-9 s after speaking ends |

**Not tested:** Windows, the clap launcher, a real lesson upload to MongoDB, lesson extraction with the real Gemini, and how the new voice pace sounds to a person.

## 3) Active files

| File | Role |
|---|---|
| `app.py` | Streamlit page; `VOICE_SPEEDS` |
| `ui/avatar.py`, `ui/hud_ring.html` | The JARVIS ring: playback and drawing |
| `ui/reply.py`, `ui/styles.css` | Reply parsing and cards, styling |
| `ui/voice_chat/index.html` | Hands-free microphone component |
| `jarvis/tutor.py` | One turn: `respond()`; terminal version: `main()` |
| `jarvis/prompts.py` | Tutor personality, level and reply format; analysis prompt |
| `jarvis/llm.py` | Groq (replies, with a backup model) and Gemini (background JSON jobs) |
| `jarvis/speech.py` | Groq Whisper with local fallback; Kokoro voice with Piper fallback; `KOKORO_SPEED`, `SENTENCE_PAUSE` |
| `jarvis/topics.py`, `reviews.py`, `learning.py`, `state.py` | Context, spaced reviews, background saving, saved state |
| `jarvis/lessons.py`, `lesson_reader.py`, `lesson_store.py` | Current lesson for the tutor, reading and extraction, MongoDB file storage |
| `jarvis/memory.py` | Database schema and learner data |
| `tests/`, `scripts/generate_embeddings.py` | Memory and lesson tests; embedding backfill |

## 4) Changes made

**Reliability**
- Fixed the endless retry in Streamlit: errors are now shown once.
- Fixed the topic being reset on every turn, praise shown as a correction, and a MongoDB problem stopping the whole app.
- Topic detection and vocabulary search may each delay a reply by 4 seconds at most.

**Speed**
- Text appears before the voice. Vocabulary and mistakes are saved in the background.
- Parsed embeddings and the Piper voice stay in memory. The app's own work per turn fell from 211 to 41 ms, and a short voice reply from about 0.7 to 0.14 s after the first one (measured before the slower pace was set).

**Voice and personality**
- Hands-free conversation replaced the recorder. Audio is not saved to disk.
- JARVIS uses short sentences, simple words and one small joke. Jokes are switched off for serious messages.
- Slower voice, pauses between sentences, and a Slow / Normal / Fast control.

**Structure**
- Split the code into `jarvis/`, `ui/`, `assets/`, `scripts/` and `tests/`.
- Deleted 61 unused files and 7 old database copies. All are still in git at `441362a9`.
- Removed outdated expectations from `test_memory`, which also failed on the original code.

**Learner data**
- Imported 6 old mistakes, then deleted 5 entries that were only capitals, spacing or punctuation.
- Such mistakes are no longer saved. Missing apostrophes still are.

**Known gaps closed (2026-12-29)**
- Lessons reach the tutor: "Teach JARVIS" on a file or pasted text extracts up to 10 words and 2 grammar points, and adds them to the prompt and the vocabulary. It works without MongoDB.
- Removed `lesson_store.extract_lesson`: nothing called it, and it relied on a broken import.
- The "New word" card shows the newest word saved in the session, a few seconds after the reply.
- Resending the same message after an error no longer stores it twice.
- Removed the pronunciation score card: nothing ever measured pronunciation. "New word" took its place.
- New design, chosen by the user from a reference picture: a HUD ring replaces the man in the videos. It moves with JARVIS's real voice and with the learner's microphone. `assets/idle.mp4` and `talking.mp4` are no longer used but were kept.
- The page shows only the ring, JARVIS's sentence, a one-line correction and the microphone button. Everything else is in the Menu.
- The microphone starts when the page opens, and is off while a window from the menu is open. **All speech near the microphone goes to Groq while the page is open.**
- Sentiment: the tutor model reports the learner's mood from the words, not from the tone of voice. It changes the ring's colour and the speaking pace. Checked with real AI on 5 messages.
- Joking mode in the menu: Off, Some or Lots. Serious subjects never get jokes.
- New voice, Kokoro, with Piper as the fallback. **The code is in place, but Kokoro has not been run yet:** its files were still downloading. Run `python -m scripts.download_voice`, then check the pace (`KOKORO_SPEED`) and the delay before he speaks.
- The avatar uses `st.iframe` instead of the deprecated `st.components.v1.html`.

## 5) Unsuccessful attempts

| Tried | What happened | Used instead |
|---|---|---|
| Record button | The learner wanted direct conversation | Hands-free component |
| Local Whisper `tiny` as the main recogniser | Misheard "since and for" | Groq `whisper-large-v3-turbo`; `tiny` is only the fallback |
| Waiting for Gemini's topic result | One call took 53.5 s | 4-second limit in Python. An HTTP timeout alone would not work, because retries extend it |
| Making the voice faster (`LENGTH_SCALE` 1.0) | Already about 215 words per minute at 1.2, too fast for a beginner | `LENGTH_SCALE` 1.6 with 0.6 s pauses (now 1.78, because Normal playback is no longer slowed down) |
| "Drop the jokes if the learner is sad" as one rule among others | The backup model still joked about surgery | A "FIRST CHECK" rule at the top of PERSONALITY |
| Several real AI tests at once | Groq's free per-minute limit (error 429) sent replies to the backup model | Space the calls about 20 s apart |

## 6) Next steps

1. **Listen to the new pace** with the learner. Adjust `KOKORO_SPEED` and `SENTENCE_PAUSE` if it sounds unnatural.
2. **Try one real lesson** and check the words Gemini picks.
3. **Agree on the structure with aziza** before merging `restructure` into `main`. Almost every source file moved, so changes to the old `tutor.py` or `memory.py` will conflict.
4. **Privacy:** `learner_memory.db` and its old copies are in the git history with real conversations. Deleting files does not remove them from the history. The repository owner must make it private or clean the history.
5. **Decide on `.venv` and `.new_venv`** (455 MB each, tracked in git). The Windows clap launcher uses `.new_venv`, so check with aziza first.
6. **Learner:** clear the review backlog. When last checked, every saved mistake was overdue.
