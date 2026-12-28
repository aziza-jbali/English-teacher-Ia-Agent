"""Speech in (Groq Whisper, local Whisper as backup) and speech out (Piper)."""
import io
import wave
from functools import lru_cache
from pathlib import Path
from threading import Lock

import numpy as np

SAMPLE_RATE = 16000
GROQ_SPEECH_MODEL = "whisper-large-v3-turbo"

MODEL_PATH = (
    Path(__file__).parent.parent / "models" / "jarvis" / "en_GB-jarvis-high.onnx"
)
# A calm, human pace for a beginner: slower words (higher = slower) and a pause,
# in seconds, between sentences.
LENGTH_SCALE = 1.6
SENTENCE_PAUSE = 0.6

_voice_lock = Lock()


# The heavy libraries are imported only when they are first needed.


@lru_cache(maxsize=1)
def _load_whisper():
    import whisper

    print("Loading the local Whisper model...")
    return whisper.load_model("tiny")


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


def generate_speech(text, output_file):
    """Speak the text in JARVIS's voice and return the WAV file's path."""

    from piper import SynthesisConfig

    if not text or not text.strip():
        raise ValueError("Speech text cannot be empty.")

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # The voice stays loaded between replies and is shared by all sessions.
    with _voice_lock, wave.open(str(output_path), "wb") as wav_file:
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

    return str(output_path.resolve())
