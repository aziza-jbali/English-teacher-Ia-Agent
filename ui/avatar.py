"""The animated avatar: one idle video, one talking video, and the voice."""
import base64
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ASSETS = Path(__file__).parent.parent / "assets"


def _data_uri(path, mime):
    data = Path(path).read_bytes()
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


@st.cache_data(show_spinner=False)
def _video(name):
    return _data_uri(ASSETS / name, "video/mp4")


def render_avatar(audio_path=None, speed=1.0):
    """Show the avatar and, if there is audio, let it speak at this speed."""
    idle = _video("idle.mp4")
    talking = _video("talking.mp4")

    audio = ""
    if audio_path and Path(audio_path).is_file():
        audio = f'<audio id="voice" src="{_data_uri(audio_path, "audio/wav")}"></audio>'
        audio += ('<button id="replay" style="padding:8px 18px;border-radius:99px;cursor:pointer;'
                  'background:#1a2030;color:#e6faff;border:1px solid rgba(34,211,238,.35)">'
                  '&#8635; Replay</button>')

    components.html(
        f"""<body style="margin:0;text-align:center">
<video id="face" src="{idle}" autoplay loop muted playsinline
  style="width:min(402px,92vw);aspect-ratio:1;object-fit:cover;border-radius:50%;
  margin:12px auto;display:block;border:1px solid #22d3ee"></video>
{audio}
<script>
  const face = document.getElementById("face"), voice = document.getElementById("voice");
  const idle = face.src;
  const show = src => {{ face.src = src; face.play().catch(() => {{}}); }};
  if (voice) {{
    voice.defaultPlaybackRate = voice.playbackRate = {speed};
    document.getElementById("replay").onclick = () => {{ voice.currentTime = 0; voice.play(); }};
    // Tell the voice_chat component when to stop and start listening.
    const channel = new BroadcastChannel("jarvis-voice");
    voice.onplaying = () => {{ channel.postMessage("speaking"); show("{talking}"); }};
    voice.onpause = voice.onended = () => {{ channel.postMessage("done"); show(idle); }};
    voice.play().catch(() => channel.postMessage("done"));
  }}
</script>""",
        height=480,
    )
