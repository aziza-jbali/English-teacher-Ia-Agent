"""The JARVIS ring and his voice."""
import base64
from pathlib import Path

import streamlit as st

RING = Path(__file__).parent / "hud_ring.html"


def render_avatar(audio_path=None, speed=1.0):
    """Show the ring and, if there is audio, let JARVIS speak at this speed."""
    audio = ""

    if audio_path and Path(audio_path).is_file():
        data = base64.b64encode(Path(audio_path).read_bytes()).decode()
        audio = (
            '<button id="replay">Replay</button>'
            f'<audio id="voice" src="data:audio/wav;base64,{data}"></audio>'
        )

    page = RING.read_text(encoding="utf-8")
    st.iframe(
        page.replace("__SPEED__", str(speed)).replace("__AUDIO__", audio),
        height="content",
        alt="JARVIS, the tutor",
    )
