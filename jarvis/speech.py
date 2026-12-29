"""Speech in (Groq Whisper, local Whisper as backup) and speech out (Kokoro, Piper as backup)."""
import io
import os
import wave
from functools import lru_cache
from pathlib import Path
from threading import Lock

import numpy as np

SAMPLE_RATE = 16000
GROQ_SPEECH_MODEL = "whisper-large-v3-turbo"

# Kokoro: the natural voice. Its files are large, so they live outside the project.
# Download them once: python -m scripts.download_voice
KOKORO_FOLDER = Path.home() / ".cache" / "jarvis" / "kokoro"
KOKORO_MODEL = KOKORO_FOLDER / "kokoro-v1.0.onnx"
KOKORO_VOICES = KOKORO_FOLDER / "voices-v1.0.bin"
# British men: bm_george, bm_fable, bm_lewis, bm_daniel.
KOKORO_VOICE = "bm_george"
# A calm, human pace for a beginner (lower = slower).
KOKORO_SPEED = 0.72
# More threads were slower when measured on a 6-core processor.
KOKORO_THREADS = max(1, min(6, (os.cpu_count() or 2) // 2))
# Slower and gentler when the learner is sad, a little livelier when happy.
MOOD_SPEED = {"sad": 0.92, "worried": 0.94, "angry": 0.95, "happy": 1.05}

# Piper: the older, more robotic voice, used if Kokoro is missing or fails.
MODEL_PATH = (
    Path(__file__).parent.parent / "models" / "jarvis" / "en_GB-jarvis-high.onnx"
)
LENGTH_SCALE = 1.78  # higher = slower

# Seconds of silence between sentences, for both voices.
SENTENCE_PAUSE = 0.6

_voice_lock = Lock()


# The heavy libraries are imported only when they are first needed.


@lru_cache(maxsize=1)
def _load_whisper():
    import whisper

    print("Loading the local Whisper model...")
    return whisper.load_model("tiny")


@lru_cache(maxsize=1)
def _load_kokoro():
    import onnxruntime
    from kokoro_onnx import Kokoro

    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = KOKORO_THREADS
    session = onnxruntime.InferenceSession(
        str(KOKORO_MODEL), options, providers=["CPUExecutionProvider"]
    )

    return Kokoro.from_session(session, str(KOKORO_VOICES))


def preload_voice():
    """Load Kokoro before the first reply needs it. Never raises."""
    try:
        if KOKORO_MODEL.is_file() and KOKORO_VOICES.is_file():
            with _voice_lock:
                _load_kokoro()
    except Exception as error:
        print(f"[Speech] Could not preload Kokoro: {error}")


@lru_cache(maxsize=1)
def _load_voice():
    from piper import PiperVoice

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"JARVIS model not found: {MODEL_PATH}")

    return PiperVoice.load(MODEL_PATH)


def _transcribe_with_groq(pcm):
    from groq import Groq

    audio = io.BytesIO()

    with wave.open(audio, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(pcm)

    # Fail quickly: there is a local backup.
    result = Groq(max_retries=0, timeout=10).audio.transcriptions.create(
        file=("speech.wav", audio.getvalue()),
        model=GROQ_SPEECH_MODEL,
    )

    return result.text.strip()


def transcribe(pcm):
    """Return the text of 16-bit mono 16 kHz PCM bytes. Nothing is saved."""

    try:
        return _transcribe_with_groq(pcm)
    except Exception as error:
        print(f"[Speech] Groq failed, using local Whisper: {error}")

    samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
    return _load_whisper().transcribe(samples, fp16=False)["text"].strip()


def _speak_with_kokoro(text, output_path, mood):
    samples, rate = _load_kokoro().create(
        text,
        voice=KOKORO_VOICE,
        speed=KOKORO_SPEED * MOOD_SPEED.get(mood, 1.0),
        lang="en-gb",
        sentence_pause=SENTENCE_PAUSE,
    )

    # Kokoro is quiet, and each voice differs: bring all of them to one volume.
    samples = samples * (0.85 / max(float(np.abs(samples).max()), 0.05))

    with wave.open(str(output_path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(rate)
        wav_file.writeframes(
            (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
        )


def _speak_with_piper(text, output_path):
    from piper import SynthesisConfig

    with wave.open(str(output_path), "wb") as wav_file:
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        # Line by line, so a heading or question gets its own pause.
        for index, line in enumerate(lines):
            if index:
                pause = int(wav_file.getframerate() * SENTENCE_PAUSE)
                wav_file.writeframes(b"\0\0" * pause)

            _load_voice().synthesize_wav(
                line,
                wav_file,
                SynthesisConfig(
                    length_scale=LENGTH_SCALE, sentence_silence=SENTENCE_PAUSE
                ),
                set_wav_format=index == 0,
            )


def generate_speech(text, output_file, mood="neutral"):
    """Speak the text in JARVIS's voice and return the WAV file's path."""

    if not text or not text.strip():
        raise ValueError("Speech text cannot be empty.")

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # The voice stays loaded between replies and is shared by all sessions.
    with _voice_lock:
        try:
            if not (KOKORO_MODEL.is_file() and KOKORO_VOICES.is_file()):
                raise FileNotFoundError(
                    "voice files missing, run: python -m scripts.download_voice"
                )
            _speak_with_kokoro(text, output_path, mood)
        except Exception as error:
            print(f"[Speech] Kokoro failed, using Piper: {error}")
            _speak_with_piper(text, output_path)

    return str(output_path.resolve())
