"""The JARVIS ring and his voice."""
import base64
from pathlib import Path

import streamlit as st

RING = Path(__file__).parent / "hud_ring.html"


# Bright and soft colour of the ring for each mood of the learner.
MOOD_COLORS = {
    "neutral": ("150,246,240", "104,186,216"),
    "happy": ("255,226,140", "226,172,92"),
    "sad": ("176,190,255", "120,132,222"),
    "worried": ("212,184,255", "158,126,216"),
    "angry": ("255,176,152", "222,122,108"),
}


def render_avatar(audio_path=None, speed=1.0, mood="neutral"):
    """Show the ring in the mood's colour and let JARVIS speak, if there is audio."""
    audio = ""

    if audio_path and Path(audio_path).is_file():
        data = base64.b64encode(Path(audio_path).read_bytes()).decode()
        audio = (
            '<button id="replay">Replay</button>'
            f'<audio id="voice" src="data:audio/wav;base64,{data}"></audio>'
        )

    bright, soft = MOOD_COLORS.get(mood, MOOD_COLORS["neutral"])
    page = RING.read_text(encoding="utf-8")
    page = page.replace("__BRIGHT__", bright).replace("__SOFT__", soft)

    # styles.css sets the real height from the column's width. Streamlit's own
    # "content" height is sometimes measured before the ring has loaded.
    st.iframe(
        page.replace("__SPEED__", str(speed)).replace("__AUDIO__", audio),
        height=576,
        alt="JARVIS, the tutor",
    )
