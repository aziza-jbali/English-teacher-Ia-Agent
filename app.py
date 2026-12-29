import base64
import html
import re
from datetime import datetime
from pathlib import Path
from threading import Thread

import streamlit as st
import streamlit.components.v1 as components

from jarvis import lessons, memory, tutor
from jarvis.lesson_reader import read_upload
from jarvis.prompts import JOKE_MODES
from jarvis.speech import generate_speech, preload_voice, transcribe
from jarvis.state import get_joke_mode, get_mood, set_joke_mode
from ui.avatar import render_avatar
from ui.reply import (
    card,
    correction_html,
    correction_line,
    parse_answer,
    plain,
    prepare_speech_text,
    short,
)


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).parent

voice_chat = components.declare_component("voice_chat", path=str(BASE_DIR / "ui" / "voice_chat"))


# --------------------------------------------------
# PAGE + THEME
# --------------------------------------------------

st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

st.markdown(
    f"<style>\n{(BASE_DIR / 'ui' / 'styles.css').read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

for key, default in {
    "messages": [],
    "draft": "",
    "turn": 0,
    "voice_speed": "Normal",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

if "tutor_session_id" not in st.session_state:
    st.session_state.tutor_session_id = tutor.initialize_tutor_session()
    st.session_state.jokes = get_joke_mode()


# --------------------------------------------------
# JARVIS VOICE
# --------------------------------------------------


@st.cache_resource(show_spinner=False)
def start_voice():
    """Load the voice once per server, while the learner says the first sentence."""
    Thread(target=preload_voice, daemon=True).start()


start_voice()

# Playback speed. Normal is 1, so the voice is not stretched and sounds natural.
VOICE_SPEEDS = {"Slow": 0.88, "Normal": 1.0, "Fast": 1.25}


# Seconds between checks for a newly saved word.
NEW_WORD_REFRESH = 5


def add_voice(message):
    """Generate the pending speech and store the result in the message."""
    try:
        audio_folder = BASE_DIR / "generated_audio"
        audio_folder.mkdir(parents=True, exist_ok=True)

        audio_filename = (
            f"tutor_response_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
        )

        message["audio_path"] = str(
            generate_speech(
                message["speech_text"],
                output_file=str(audio_folder / audio_filename),
                mood=message.get("mood", "neutral"),
            )
        )

    except Exception as error:
        message["tts_error"] = (
            f"The tutor replied in text, but speech generation failed: {error}"
        )

    message["speech_text"] = None


# --------------------------------------------------
# SEND MESSAGE
# --------------------------------------------------


def send_message():
    text = st.session_state.draft.strip()

    if not text:
        return

    st.session_state.turn += 1

    st.session_state.messages.append({"role": "user", "content": text})

    try:
        with st.spinner("Tutor is thinking..."):
            answer = tutor.respond(text, st.session_state.tutor_session_id)

        if answer:
            assistant_message = {
                "role": "assistant",
                "content": answer,
                "audio_path": None,
                "tts_error": None,
                "user_text": text,
                "mood": get_mood(),
                # Spoken at the end of the page, after the text is visible.
                "speech_text": prepare_speech_text(answer),
            }

            st.session_state.messages.append(assistant_message)
            st.session_state.draft = ""

        else:
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": (
                        "Tutor did not return a response. "
                        "Your text is still in the editor so you can retry."
                    ),
                    "audio_path": None,
                }
            )

    except Exception as error:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"Tutor error: {error}. Your text is still in the editor.",
                "audio_path": None,
            }
        )


def on_voice():
    """
    Transcribe what the learner just said and send it.
    The audio goes to Groq, or to the local model if Groq fails. It is not saved.
    """
    value = st.session_state.voice_chat

    if not value:
        return

    try:
        with st.spinner("Listening to you..."):
            text = transcribe(base64.b64decode(value["audio"]))

    except Exception as error:
        text = ""
        st.toast(f"Transcription failed: {error}", icon="⚠️")

    if text:
        st.session_state.draft = text
        send_message()
    else:
        # A new turn number tells the component to listen again.
        st.session_state.turn += 1


# --------------------------------------------------
# LATEST TUTOR REPLY → HUD DATA
# --------------------------------------------------

last = next(
    (m for m in reversed(st.session_state.messages) if m["role"] == "assistant"), None
)

parsed = parse_answer(last["content"]) if last else {}

if last:
    caption = short(parsed.get("answer") or last["content"])
else:
    caption = "Hi! I'm listening. Just start talking."


# --------------------------------------------------
# MENU CONTENT
# --------------------------------------------------


@st.fragment(run_every=NEW_WORD_REFRESH)
def new_word_card():
    """Words are saved in the background after the reply, so look again regularly."""
    word = memory.get_latest_session_word(st.session_state.tutor_session_id)

    if word:
        term, meaning_en, meaning_ar = word
        body = (
            f'<div class="hud-value"><span class="new">{html.escape(term)}</span><br>'
            f"{html.escape(short(meaning_en, 90))}"
            f'<div dir="rtl">{html.escape(short(meaning_ar, 90))}</div></div>'
        )
    else:
        body = '<div class="hud-value hud-muted">New words will appear here.</div>'

    st.markdown(card("New word", body), unsafe_allow_html=True)


# title, icon, message sent to the tutor or window to open
ACTIVITIES = [
    ("Daily conversation", "chat", "Let's practise a daily conversation. Ask me a question."),
    ("Grammar", "school", "Teach me one grammar point with examples and a short exercise."),
    ("Writing", "edit", "Give me a short writing topic, then correct what I write."),
    ("My lessons", "menu_book", "knowledge"),
    ("My mistakes", "replay", "mistakes"),
    ("My progress", "monitoring", "progress"),
    ("Conversation history", "history", "history"),
]
WINDOWS = ("knowledge", "mistakes", "progress", "history")


def choose_activity(action):
    st.session_state.menu = False

    if action in WINDOWS:
        st.session_state.window = action
    else:
        st.session_state.draft = action
        send_message()


def send_from_menu():
    st.session_state.menu = False
    send_message()


# The window to open in this run, if any. The microphone is off while it is open.
window = st.session_state.pop("window", None)


# --------------------------------------------------
# NAVBAR: EVERYTHING EXCEPT THE CONVERSATION
# --------------------------------------------------

with st.container(key="navbar"):
    with st.popover("Menu", icon=":material/menu:", key="menu", on_change="rerun"):
        st.text_input("Type a message", key="draft", placeholder="Write in English...")
        st.button("Send", type="primary", use_container_width=True,
                  on_click=send_from_menu)

        for title, icon, action in ACTIVITIES:
            st.button(title, icon=f":material/{icon}:", key=f"activity_{icon}",
                      on_click=choose_activity, args=(action,), use_container_width=True)

        st.markdown(
            card(
                "Correction",
                f'<div class="hud-value">'
                f"{correction_html(last.get('user_text') if last else None, parsed.get('correction'))}"
                f"</div>",
            ),
            unsafe_allow_html=True,
        )
        new_word_card()

        with st.container(key="speedcard"):
            # Changing the speed plays the latest reply again at the new speed.
            st.radio("Voice speed", list(VOICE_SPEEDS), key="voice_speed", horizontal=True)
            st.radio("Jokes", list(JOKE_MODES), key="jokes", horizontal=True,
                     on_change=lambda: set_joke_mode(st.session_state.jokes))


# --------------------------------------------------
# THE CONVERSATION: ONLY JARVIS, HIS SENTENCE AND THE MICROPHONE
# --------------------------------------------------

# Filled again at the end of the page when the voice is ready. The key is
# for styles.css; it is here because a key can be used only once per run.
with st.container(key="ring"):
    avatar_slot = st.empty()

with avatar_slot.container():
    render_avatar(
        last.get("audio_path") if last else None,
        VOICE_SPEEDS[st.session_state.voice_speed],
        last.get("mood", "neutral") if last else "neutral",
    )

st.markdown(f'<div class="caption">{html.escape(caption)}</div>', unsafe_allow_html=True)

fix = correction_line(last.get("user_text"), parsed.get("correction")) if last else ""

if fix:
    st.markdown(f'<div class="fix hud-value">{fix}</div>', unsafe_allow_html=True)

voice_slot = st.empty()

if last and last.get("tts_error"):
    voice_slot.caption(last["tts_error"])

with st.container(key="talkbar"):
    voice_chat(
        turn=st.session_state.turn,
        speech_coming=bool(last and last.get("speech_text")),
        paused=window is not None,
        key="voice_chat",
        on_change=on_voice,
    )


# --------------------------------------------------
# WINDOWS OPENED FROM THE MENU
# --------------------------------------------------

def session_notes():
    replies = [m for m in st.session_state.messages
               if m["role"] == "assistant" and m.get("user_text")]
    words, tips, mistakes = [], [], []
    for m in replies:
        p = parse_answer(m["content"])
        if p.get("new_word"):
            words.append(plain(p["new_word"]))
        if p.get("why"):
            tips.append(plain(p["why"]))
        fixed = plain(p.get("correction", ""))
        # skip praise such as "already correct": it is not a mistake
        if fixed and "already correct" not in fixed.lower():
            clean = lambda t: re.sub(r"\W+", "", t.lower())
            if clean(fixed) != clean(m["user_text"]):
                mistakes.append((m["user_text"], fixed))
    return replies, words, tips, mistakes


def teach_lesson(text, title):
    """Give the lesson to the tutor and show the result."""
    try:
        with st.spinner("JARVIS is reading your lesson..."):
            lesson = lessons.learn_lesson(text, title)
        tutor.learn_lesson_words(lesson)
        st.success(
            f"JARVIS now knows this lesson: {len(lesson['words'])} words and "
            f"{len(lesson['grammar'])} grammar points."
        )
        if lesson["shortened"]:
            st.warning("The lesson is long, so only the first part was read.")
    except Exception as error:
        st.error(f"Could not read the lesson: {error}")


# on_dismiss="rerun" turns the microphone on again when a window is closed.
@st.dialog("My lessons", width="large", on_dismiss="rerun")
def knowledge_dialog():
    file = st.file_uploader("Upload your lesson (PDF, DOCX or TXT)",
                            type=["pdf", "docx", "txt"], key="knowledge_file")
    if file is not None:
        try:
            # Imported here so a MongoDB problem cannot stop the whole app.
            from jarvis.lesson_store import save_file

            with st.spinner("Saving to MongoDB..."):
                save_file(file.getvalue(), file.name)
            st.success(f"Stored in MongoDB: {file.name} ({file.size / 1024:.1f} KB)")
        except Exception as error:
            st.error(f"Could not save the file: {error}")

        # Works even when MongoDB is unavailable.
        if st.button("Teach JARVIS this file", type="primary"):
            try:
                text = read_upload(file.getvalue(), file.name)
            except Exception as error:
                st.error(f"Could not read the file: {error}")
            else:
                teach_lesson(text, file.name)

    with st.expander("Or paste your lesson"):
        pasted = st.text_area("Lesson text", key="knowledge_text", height=160,
                              label_visibility="collapsed")
        if st.button("Teach JARVIS this text", disabled=not pasted.strip()):
            teach_lesson(pasted, "Pasted lesson")

    lesson = lessons.get_current_lesson()
    if lesson:
        st.markdown("**Current lesson**")
        st.text(lesson["title"])
        for word in lesson["words"]:
            st.text(f"• {word['term']}: {word['meaning_en']} ({word['meaning_ar']})")
        for point in lesson["grammar"]:
            st.text(f"• {point['name']}: {point['rule']}")
        if st.button("Stop using this lesson"):
            lessons.clear_current_lesson()
            st.rerun(scope="fragment")

    _, words, tips, _ = session_notes()
    if words or tips:
        st.markdown("**Notes from this conversation**")
        for item in words + tips:
            st.text("• " + item)


@st.dialog("My mistakes", width="large", on_dismiss="rerun")
def mistakes_dialog():
    # Saved mistakes from every session, newest first.
    saved = memory.get_mistakes()
    if not saved:
        st.write("No mistakes recorded yet.")
    for _, wrong, right, *_ in reversed(saved[-20:]):
        st.text(f"You: {wrong}\nBetter: {right}")


@st.dialog("My progress", width="large", on_dismiss="rerun")
def progress_dialog():
    replies, words, tips, mistakes = session_notes()
    st.caption("This conversation")
    a, b, c = st.columns(3)
    a.metric("Messages", len(replies))
    b.metric("Corrections", len(mistakes))
    c.metric("Notes", len(words) + len(tips))

    st.caption("All conversations")
    stats = memory.get_learning_stats()
    a, b, c = st.columns(3)
    a.metric("Saved mistakes", stats["total_mistakes"])
    b.metric("Correct reviews", stats["correct_answers"])
    c.metric("Reviews due", stats["due_reviews"])


@st.dialog("Conversation history", width="large", on_dismiss="rerun")
def history_dialog():
    if not st.session_state.messages:
        st.caption("Nothing here yet.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            audio_path = message.get("audio_path")

            if message["role"] == "assistant" and audio_path:
                if Path(audio_path).is_file():
                    st.audio(audio_path, format="audio/wav")
                else:
                    st.warning("The tutor's audio file is no longer available.")


if window:
    {
        "knowledge": knowledge_dialog,
        "mistakes": mistakes_dialog,
        "progress": progress_dialog,
        "history": history_dialog,
    }[window]()


# --------------------------------------------------
# VOICE FOR THE LATEST REPLY (KEEP LAST: THE TEXT IS ALREADY VISIBLE)
# --------------------------------------------------

if last and last.get("speech_text"):
    with voice_slot, st.spinner("JARVIS is preparing his voice..."):
        add_voice(last)

    if last["tts_error"]:
        # Show the error, and let the voice conversation listen again.
        st.session_state.turn += 1
        st.rerun()
    else:
        voice_slot.empty()

        with avatar_slot.container():
            render_avatar(
                last["audio_path"],
                VOICE_SPEEDS[st.session_state.voice_speed],
                last.get("mood", "neutral"),
            )
