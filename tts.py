
import asyncio
import edge_tts
from pathlib import Path


# --------------------------------------------------
# TTS CONFIGURATION
# --------------------------------------------------

VOICE = "en-US-JennyNeural"

RATE = "-10%"
VOLUME = "+0%"


# --------------------------------------------------
# GENERATE SPEECH
# --------------------------------------------------

async def _generate_speech_async(text, output_file):

    communicate = edge_tts.Communicate(
        text=text,
        voice=VOICE,
        rate=RATE,
        volume=VOLUME
    )

    await communicate.save(str(output_file))


def generate_speech(text, output_file="tutor_response.mp3"):

    if not text or not text.strip():
        raise ValueError("Speech text cannot be empty.")

    output_path = Path(output_file)

    asyncio.run(
        _generate_speech_async(text, output_path)
    )

    return str(output_path.resolve())
