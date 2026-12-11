
"""Animated hologram avatar for the English Tutor.

Features:
  * Idle breathing, glowing eyes, scan line and floating particles.
  * Audio-reactive halo and facial animation.
  * Multiple approximate mouth shapes driven by audio energy and frequency.
  * Smooth mouth transitions.
  * Autoplay attempt with a manual replay fallback.
  * Compatible with the existing Streamlit render_avatar() interface.

Note:
  Mouth shapes are audio-reactive approximations, not phoneme-level lip-sync.
"""

import base64
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


@st.cache_data(show_spinner=False)
def _b64(path: str) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")


_HTML = r"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">

<style>
:root {
  --lvl: 0;
  --mouth: 0;
}

* {
  box-sizing: border-box;
}

html, body {
  margin: 0;
  background: transparent;
  overflow: hidden;
}

body {
  display: flex;
  flex-direction: column;
  align-items: center;
  font-family: Inter, system-ui, Segoe UI, sans-serif;
}

.wrap {
  position: relative;
  width: min(430px, calc(100% - 24px));
  aspect-ratio: 1;
  margin-top: 8px;
}

.halo {
  position: absolute;
  inset: -7%;
  border-radius: 50%;
  filter: blur(20px);
  background: radial-gradient(
    circle,
    rgba(34, 211, 238, calc(.16 + var(--lvl) * .55)) 45%,
    transparent 72%
  );
  animation: halo 5s ease-in-out infinite;
}

@keyframes halo {
  0%, 100% { transform: scale(.97); }
  50% { transform: scale(1.04); }
}

.disc {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  overflow: hidden;
  border: 1.5px solid #22d3ee;
  background: #030a14;
  box-shadow: 0 0 calc(28px + var(--lvl) * 60px)
    rgba(34, 211, 238, .38);
}

.fig {
  position: absolute;
  inset: 0;
  transform-origin: 50% 75%;
  animation: breathe 6s ease-in-out infinite;
}

@keyframes breathe {
  0%, 100% { transform: scale(1) translateY(0); }
  50% { transform: scale(1.018) translateY(-.7%); }
}

.fig img {
  width: 100%;
  height: 100%;
  display: block;
}

/* Eye glow and blinking */

.eye {
  position: absolute;
  top: 36.7%;
  width: 6%;
  height: 3.4%;
  border-radius: 50%;
  transform: translate(-50%, -50%);
  background: radial-gradient(
    circle,
    rgba(190, 255, 255, .95),
    rgba(34, 211, 238, 0) 70%
  );
  mix-blend-mode: screen;
  animation: eye 5s infinite;
}

.eye.l { left: 44.4%; }
.eye.r { left: 55.6%; }

@keyframes eye {
  0%, 90%, 100% { opacity: .5; }
  93% { opacity: .04; }
  96% { opacity: .7; }
}

.speaking .eye {
  opacity: .85;
  animation: eye 5s infinite;
}

/* Subtle cheek glow while speaking */

.cheek {
  position: absolute;
  top: 48.5%;
  width: 11%;
  height: 6%;
  border-radius: 50%;
  background: rgba(34, 211, 238, .0);
  filter: blur(9px);
  opacity: 0;
  transition: opacity .25s ease;
  pointer-events: none;
}

.cheek.l { left: 32%; }
.cheek.r { right: 32%; }

.speaking .cheek {
  opacity: calc(.12 + var(--lvl) * .5);
}

/* Mouth: several audio-reactive shapes */

.mouth {
  position: absolute;
  left: 50%;
  top: 51%;
  width: 1%;
  height: 1%;
  border-radius: 50%;
  transform: translate(-50%, -50%) scale(.5);
  opacity: 0;
  background: rgba(2, 12, 28, .96);
  border: 1px solid rgba(34, 211, 238, .7);
  box-shadow: 0 0 8px rgba(34, 211, 238, .6);
  transition:
    width .085s ease-out,
    height .085s ease-out,
    border-radius .1s ease,
    opacity .12s ease,
    transform .085s ease-out;
}

.speaking .mouth {
  opacity: .95;
}

/* Small mouth / closed consonant approximation */

.mouth.shape-small {
  width: 3%;
  height: 1%;
  border-radius: 50%;
  transform: translate(-50%, -50%) scale(1);
}

/* Wide mouth / smile-like sound approximation */

.mouth.shape-wide {
  width: 7%;
  height: 2%;
  border-radius: 10% 10% 50% 50%;
  transform: translate(-50%, -50%) scale(1);
}

/* Normal open mouth */

.mouth.shape-open {
  width: 5.5%;
  height: calc(2% + var(--mouth) * 3.5%);
  border-radius: 50%;
  transform: translate(-50%, -50%) scale(1);
}

/* Rounded mouth */

.mouth.shape-round {
  width: 4%;
  height: 4%;
  border-radius: 50%;
  transform: translate(-50%, -50%) scale(1);
}

/* Scan line */

.scan {
  position: absolute;
  left: 0;
  right: 0;
  height: 16%;
  top: -16%;
  pointer-events: none;
  mix-blend-mode: screen;
  background: linear-gradient(
    to bottom,
    transparent,
    rgba(34, 211, 238, .16),
    transparent
  );
  animation: scan 7s linear infinite;
}

@keyframes scan {
  to { top: 100%; }
}

/* Floating particles */

.dust {
  position: absolute;
  bottom: -3%;
  border-radius: 50%;
  background: #7defff;
  pointer-events: none;
  opacity: 0;
  animation: rise linear infinite;
}

@keyframes rise {
  0% {
    transform: translateY(0);
    opacity: 0;
  }
  15% { opacity: .8; }
  100% {
    transform: translateY(-420px);
    opacity: 0;
  }
}

/* Playback button */

.tap {
  margin-top: 14px;
  border: 0;
  border-radius: 999px;
  padding: 9px 18px;
  font: 600 13px inherit;
  cursor: pointer;
  color: #04202a;
  background: #22d3ee;
  display: none;
}

.tap.show {
  display: block;
}

.tap.ghost {
  background: rgba(255, 255, 255, .08);
  color: #d9f7ff;
  border: 1px solid rgba(255, 255, 255, .15);
}

@media (prefers-reduced-motion: reduce) {
  .scan, .dust, .fig, .halo {
    animation: none !important;
  }
}
</style>
</head>

<body>

<div class="wrap" id="wrap">
  <div class="halo"></div>

  <div class="disc">
    <div class="fig">

      <img
        src="data:image/png;base64,__IMG__"
        alt="Your English tutor"
      >

      <div class="eye l"></div>
      <div class="eye r"></div>

      <div class="cheek l"></div>
      <div class="cheek r"></div>

      <div class="mouth shape-small" id="mouth"></div>

    </div>

    <div class="scan"></div>
    <div id="dust"></div>
  </div>
</div>

<button class="tap" id="tap">&#9654;&nbsp; Tap to hear her</button>

<script>
(function () {

  var SRC = "__AUDIO__";
  var KEY = "tutor_played___ID__";

  var root = document.documentElement;
  var wrap = document.getElementById("wrap");
  var tap = document.getElementById("tap");
  var dust = document.getElementById("dust");
  var mouth = document.getElementById("mouth");

  /* Floating particles */

  for (var i = 0; i < 16; i++) {
    var d = document.createElement("span");
    d.className = "dust";

    var size = 1.5 + Math.random() * 2.5;

    d.style.cssText =
      "left:" + (8 + Math.random() * 84) + "%;" +
      "width:" + size + "px;" +
      "height:" + size + "px;" +
      "animation-duration:" + (7 + Math.random() * 8) + "s;" +
      "animation-delay:-" + (Math.random() * 12) + "s";

    dust.appendChild(d);
  }

  var audio = null;
  var ctx = null;
  var analyser = null;
  var buffer = null;
  var frequencyBuffer = null;

  var level = 0;
  var targetLevel = 0;
  var smoothFrequency = 0;
  var currentShape = "small";

  function setMouthShape(shape) {
    if (shape === currentShape) return;

    mouth.className = "mouth shape-" + shape;
    currentShape = shape;
  }

  /* Smooth audio analysis and facial animation */

  function animationLoop() {

    if (analyser && audio && !audio.paused && !audio.ended) {

      analyser.getByteTimeDomainData(buffer);
      analyser.getByteFrequencyData(frequencyBuffer);

      /* RMS: approximate loudness */

      var sum = 0;

      for (var i = 0; i < buffer.length; i++) {
        var sample = (buffer[i] - 128) / 128;
        sum += sample * sample;
      }

      var rms = Math.sqrt(sum / buffer.length);

      targetLevel = Math.min(1, rms * 5);

      /* Frequency centroid: rough tonal information */

      var weighted = 0;
      var total = 0;

      for (var j = 1; j < frequencyBuffer.length; j++) {
        var value = frequencyBuffer[j];

        weighted += j * value;
        total += value;
      }

      var centroid = total > 0 ? weighted / total : 0;

      smoothFrequency += (centroid - smoothFrequency) * 0.18;

      /* Approximate mouth shape selection */

      if (targetLevel < 0.055) {

        setMouthShape("small");

      } else if (smoothFrequency < 17) {

        setMouthShape("round");

      } else if (smoothFrequency > 42 && targetLevel < 0.42) {

        setMouthShape("wide");

      } else {

        setMouthShape("open");
      }

    } else {

      targetLevel = 0;
      setMouthShape("small");
    }

    /* Smooth attack and release */

    var smoothing = targetLevel > level ? 0.32 : 0.16;

    level += (targetLevel - level) * smoothing;

    root.style.setProperty("--lvl", level.toFixed(3));
    root.style.setProperty("--mouth", level.toFixed(3));

    requestAnimationFrame(animationLoop);
  }

  animationLoop();

  if (!SRC) {
    return;
  }

  audio = new Audio(SRC);
  audio.preload = "auto";

  audio.addEventListener("play", function () {
    wrap.classList.add("speaking");
  });

  audio.addEventListener("ended", function () {
    wrap.classList.remove("speaking");
    setMouthShape("small");
    showTap("&#8635;&nbsp; Replay", true);
  });

  audio.addEventListener("pause", function () {
    wrap.classList.remove("speaking");
    setMouthShape("small");
  });

  /* Audio analyser */

  function setupAudio() {

    if (ctx) return;

    var AudioContextClass =
      window.AudioContext || window.webkitAudioContext;

    if (!AudioContextClass) {
      throw new Error("Web Audio API is not supported.");
    }

    ctx = new AudioContextClass();

    var source = ctx.createMediaElementSource(audio);

    analyser = ctx.createAnalyser();
    analyser.fftSize = 1024;
    analyser.smoothingTimeConstant = 0.75;

    buffer = new Uint8Array(analyser.fftSize);
    frequencyBuffer = new Uint8Array(analyser.frequencyBinCount);

    source.connect(analyser);
    analyser.connect(ctx.destination);
  }

  function markPlayed() {
    try {
      sessionStorage.setItem(KEY, "1");
    } catch (e) {}
  }

  function showTap(label, ghost) {
    tap.innerHTML = label;
    tap.className = "tap show" + (ghost ? " ghost" : "");
  }

  /* Playback */

  async function start() {

    try {

      setupAudio();

      if (ctx.state !== "running") {
        await ctx.resume();
      }

      if (ctx.state !== "running") {
        showTap("&#9654;&nbsp; Tap to hear her");
        return;
      }

      audio.currentTime = 0;

      await audio.play();

      markPlayed();

      showTap("&#8635;&nbsp; Replay", true);

    } catch (error) {

      console.warn("Avatar playback needs user interaction:", error);

      showTap("&#9654;&nbsp; Tap to hear her");
    }
  }

  tap.addEventListener("click", start);

  /* Try autoplay once for every new message */

  var alreadyPlayed = false;

  try {
    alreadyPlayed = sessionStorage.getItem(KEY) === "1";
  } catch (e) {}

  if (alreadyPlayed) {

    showTap("&#8635;&nbsp; Replay", true);

  } else {

    start();
  }

})();
</script>

</body>
</html>
"""


def render_avatar(image_path, audio_path=None, msg_id="idle", height=520):
    """Display the animated tutor.

    Args:
        image_path: Path to the tutor avatar image.
        audio_path: Optional path to the generated TTS MP3.
        msg_id: Change this for every new tutor response.
        height: Streamlit component height.
    """

    image_path = Path(image_path)

    if not image_path.is_file():
        st.error(f"Avatar image not found: {image_path}")
        return

    audio_src = ""

    if audio_path and Path(audio_path).is_file():
        audio_src = (
            "data:audio/mpeg;base64,"
            + _b64(str(audio_path))
        )

    safe_id = "".join(
        ch for ch in str(msg_id)
        if ch.isalnum() or ch in "-_"
    )

    html = (
        _HTML
        .replace("__IMG__", _b64(str(image_path)))
        .replace("__AUDIO__", audio_src)
        .replace("__ID__", safe_id)
    )

    components.html(html, height=height)
