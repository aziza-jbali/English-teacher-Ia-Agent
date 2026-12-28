# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A single-user English tutor with an Arabic-speaking learner in mind: a Streamlit UI with speech in (Whisper), speech out (Piper "JARVIS" voice) and an animated avatar, backed by long-term learner memory in SQLite (mistakes, vocabulary, topics, spaced reviews). Python 3.11.

## Layout

- `app.py`: the Streamlit page. `ui/`: avatar, reply cards, `styles.css` and the `voice_chat` component.
- `jarvis/`: everything else. `tutor.py` (one turn), `llm.py` (Groq and Gemini), `prompts.py`, `topics.py`, `reviews.py`, `learning.py` (background saving), `state.py`, `speech.py`, `memory.py` (all SQL), `lesson_*.py`.
- `assets/` (avatar videos), `models/` (Piper voice), `scripts/`, `tests/`.
- `learner_memory.db` in the root is the real database.

`.venv/` and `.new_venv/` are Windows virtualenvs committed to git (about 34,800 tracked files). Exclude them from searches, and don't use them on Linux/macOS. `start_clap_listener.bat` uses `.new_venv`.

## Setup

```bash
python3.11 -m venv venv && source venv/bin/activate   # venv/ is gitignored
pip install -r requirements.txt
```

PyAudio is installed on Windows only; it is only used by `clap_listener.py`. The app passes raw audio to Whisper, so it does not need `ffmpeg`.

`.env` in the project root:

- `GEMINI_API_KEY` and `GROQ_API_KEY`: both required; `jarvis/llm.py` raises on import without them.
- `MONGODB_URI`: needed only for lesson uploads.

## Commands

Run everything from the project root:

```bash
streamlit run app.py                      # the app
python -m jarvis.tutor                    # same tutor in the terminal, no voice
python -m scripts.generate_embeddings     # backfill missing vocabulary embeddings (calls Gemini, writes the real DB)
```

`clap_listener.py` (two claps launch the app) is Windows-only: it uses `subprocess.CREATE_NEW_CONSOLE`, and `start_clap_listener.bat` has hardcoded paths.

No linter or build step is configured.

### Tests

The tests are standalone scripts, not a pytest suite: their code runs at import. Run one at a time:

```bash
python -m tests.test_memory
python -m tests.test_memory_full
python -m tests.test_vocabulary_timeline
```

They cover `jarvis/memory.py` only, with a separate database and fake embeddings. New ones should do the same: set `memory.DB_PATH` to a temporary file and replace `memory.generate_embedding` before calling `init_db()`.

To test turns without real AI calls, replace `llm._gemini` and `llm._groq`: every Gemini text request goes through `llm.ask_gemini`, and every reply through `llm.generate_tutor_response`.

## Architecture

`app.py` (UI) → `tutor.respond(message, session_id)` (one turn) → `memory.py` (all learner data) → `learner_memory.db`. `app.py` shows the text first; at the very end of the page, `add_voice` calls `speech.generate_speech` and `app.py` refills the avatar slot, so keep that step last. `ui/avatar.py` plays it over `idle.mp4`/`talking.mp4`. The pace is for a beginner (about 125 words per minute): `LENGTH_SCALE` and `SENTENCE_PAUSE` in `speech.py` shape the voice, and `VOICE_SPEEDS` in `app.py` sets the playback rate.

### Two LLM providers

- **Groq** (`GROQ_MODEL`) writes the tutor's reply, in `generate_tutor_response`. One call per normal turn, falling back to `GROQ_BACKUP_MODEL` on rate limits, outages or a withdrawn model. Both use `reasoning_effort="low"` for speed. Keep `SYSTEM_PROMPT` short: the free tier limits tokens per minute.
- **Gemini** (`FAST_MODEL`) does the background JSON jobs through `ask_gemini`, which retries and returns a dict: topic detection, turn analysis (vocabulary and mistakes), review grading. Gemini also makes the embeddings in `memory.py`.

### One turn in `tutor.respond`

`respond` raises errors for the interface to show; the terminal loop (`tutor.main`) is a thin wrapper around it. `init_db()` runs once per session, in `initialize_tutor_session`. For a normal message:

1. Save the user message.
2. Detect the topic, waiting at most `LOOKUP_TIMEOUT` seconds (a late result, or one below 0.65 confidence, is ignored) and record timeline events.
3. Retrieve related vocabulary (same time limit; skipped if late) and learning history.
4. Build one system prompt from `SYSTEM_PROMPT` plus all memory contexts, add the last 10 messages, and call Groq.
5. Save the reply and return it.
6. In the background, `learn_from_turn` makes one Gemini call and saves the mistake and the vocabulary from both messages.

Steps 2, 3 and 6 are skipped when the learner starts or pauses reviews. Review answers return early and never reach Groq.

Background work runs on a single-worker executor (`_background`) to keep turns in order. It must not call Streamlit or raise. New vocabulary and mistakes appear a few seconds after the reply.

### Reviews are controlled by Python, not the LLM

Start/pause intent is matched by regex (`wants_to_start_reviews`, `wants_to_pause_reviews`). An answer only counts if it begins with `My answer to the review is:`. Answers are graded by exact match first, then Gemini, and the reply is a fixed string with no Groq call. A wrong answer keeps the same review active. An ordinary message during a review pauses it without scoring. The system prompt tells the model never to run reviews itself; keep that separation.

State is stored in the `tutor_state` key/value table (`active_review_id`, `review_session_active`, `main_topic`, `subtopics`), so it is global: two open browser sessions share it. `initialize_tutor_session` clears the topic when a session starts. Intervals are `REVIEW_INTERVALS` in `memory.py`; the schedule lives on the `mistakes` table, while `mistake_review_state` and `review_attempts` are leftovers.

### Hands-free voice conversation

`ui/voice_chat/index.html` is a Streamlit component (plain JS, no build step). It detects the end of a sentence by silence (`SILENCE_MS`), sends 16 kHz PCM to `on_voice` in `app.py`, and `on_voice` transcribes it with `speech.transcribe` (Groq Whisper; the local `tiny` model is only a fallback) and calls `send_message`. No audio is saved to disk.

It must not listen while JARVIS speaks. The avatar iframe announces `speaking`/`done` on the `jarvis-voice` BroadcastChannel; a turn that ends without speech resumes listening through a changed `turn` argument. Any new way of ending a turn has to trigger one of the two, or the component stays stuck on "answering".

### The reply format is a contract

The three headings required by `SYSTEM_PROMPT` (`English correction:`, `Why / More natural English:`, `Answer:`) are parsed in `ui/reply.py`: `parse_answer` for the UI cards and `prepare_speech_text` for speech. The fixed review replies in `tutor.py` use them too. Change them in all of these places together. If `Answer:` is missing, `prepare_speech_text` speaks the whole reply.

### Lesson upload is unfinished

The "What I’ve Learned" dialog stores the uploaded file in MongoDB GridFS (`lesson_store.save_file`) and stops there. `lesson_store.extract_lesson`, which uses Gemini to pull out vocabulary and grammar, is never called by the app; pasted lesson text isn't saved; and the tutor never sees any lesson content.

### Memory model

- `init_db()` is both schema creation and migration. It runs at the start of each session and also backfills the topic graph from existing rows, so changes to it must be idempotent.
- `vocabulary_items` is the live vocabulary table; `vocabulary` is legacy.
- New vocabulary is embedded, compared with every stored embedding, and linked in `semantic_relationships` (≥0.65 `similar`, ≥0.85 `strong`). Embeddings are JSON text in SQLite; `_find_similar` keeps the parsed vectors in memory by item ID, so code that ever changes a stored embedding must also clear `_vectors`. An embedding failure doesn't block saving.
- Topics are a dynamic graph (`topics`, `topic_aliases`, `topic_relationships`, `vocabulary_topic_links`) with no hardcoded mapping. `normalize_topic` **creates** the topic if it doesn't exist; use `_find_topic` or `normalize_topic_name` for lookups without side effects.
- `learning_history` is the timeline. `save_learning_event` removes duplicates per message and also creates topic parent/child edges.
- `hybrid_retrieve_vocabulary` ranks by similarity, plus a small bonus for topic closeness and frequency.
- Use `memory.get_connection()` for database access: it commits, rolls back and closes. A plain `with sqlite3.connect(...)` never closes the connection.

## Known issues

- The user's message is saved before the Groq call, so resending after an error stores it twice.
- The "New word" card and the pronunciation score are never filled: the prompt has no such heading and nothing sets `pron_score`.
- `learner_memory.db` is tracked in git and holds real conversations. Every app run modifies it, so check that it isn't staged by accident.
