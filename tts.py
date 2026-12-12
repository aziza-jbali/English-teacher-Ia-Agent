# # import asyncio
# # import edge_tts
# # from pathlib import Path


# # # --------------------------------------------------
# # # TTS CONFIGURATION
# # # --------------------------------------------------

# # VOICE = "en-US-JennyNeural"

# # RATE = "-10%"
# # VOLUME = "+0%"


# # # --------------------------------------------------
# # # GENERATE SPEECH
# # # --------------------------------------------------

# # async def _generate_speech_async(text, output_file):

# #     communicate = edge_tts.Communicate(
# #         text=text,
# #         voice=VOICE,
# #         rate=RATE,
# #         volume=VOLUME
# #     )

# #     await communicate.save(str(output_file))


# # def generate_speech(text, output_file="tutor_response.mp3"):

# #     if not text or not text.strip():
# #         raise ValueError("Speech text cannot be empty.")

# #     output_path = Path(output_file)

# #     asyncio.run(
# #         _generate_speech_async(text, output_path)
# #     )

# #     return str(output_path.resolve())


# import os
# import time
# import requests
# from pathlib import Path
# from dotenv import load_dotenv


# # --------------------------------------------------
# # TTS CONFIGURATION
# # --------------------------------------------------

# load_dotenv(Path(__file__).with_name(".env"))

# API_KEY = os.getenv("VOISPARK_API_KEY")

# VOICE_ID = os.getenv(
#     "VOISPARK_VOICE_ID",
#     "1dfe1969-8f9f-46f4-9fc0-4375fdd6b62f"
# )

# MODEL_ID = os.getenv(
#     "VOISPARK_MODEL_ID",
#     "elevenlabs/eleven_multilingual_v2"
# )

# BASE_URL = "https://api.voispark.com/api/v2"

# SPEECH_SPEED = 0.85
# MAX_WAIT_ATTEMPTS = 60

# HEADERS = {
#     "Authorization": f"Bearer {API_KEY}",
#     "Content-Type": "application/json"
# }


# # --------------------------------------------------
# # GENERATE SPEECH
# # --------------------------------------------------

# def generate_speech(text, output_file="tutor_response.mp3"):

#     if not text or not text.strip():
#         raise ValueError("Speech text cannot be empty.")

#     if not API_KEY:
#         raise ValueError("VOISPARK_API_KEY is missing from .env")

#     output_path = Path(output_file)
#     output_path.parent.mkdir(parents=True, exist_ok=True)

#     print("Connecting to VoiSpark...")

#     # Start speech generation
#     response = requests.post(
#         f"{BASE_URL}/tts/generate",
#         headers=HEADERS,
#         json={
#             "voice_id": VOICE_ID,
#             "model_id": MODEL_ID,
#             "text": text,
#             "configs": {
#                 "speed": SPEECH_SPEED
#             },
#             "sync": False
#         },
#         timeout=60
#     )

#     response.raise_for_status()

#     result = response.json()

#     if result.get("code") != 0:
#         raise RuntimeError(f"VoiSpark error: {result}")

#     task_id = result["data"]["task_id"]

#     print("Speech generation started. Waiting...")

#     # Wait for generated audio
#     audio_url = None

#     for attempt in range(MAX_WAIT_ATTEMPTS):

#         time.sleep(2)

#         task_response = requests.get(
#             f"{BASE_URL}/tts/task/{task_id}",
#             headers=HEADERS,
#             timeout=30
#         )

#         task_response.raise_for_status()

#         task_result = task_response.json()

#         if task_result.get("code") != 0:
#             raise RuntimeError(f"Task error: {task_result}")

#         task_data = task_result.get("data") or {}
#         status = task_data.get("status")

#         print("Status:", status)

#         if status == "success":
#             audio_url = (task_data.get("details") or {}).get("url")
#             break

#         if status in ("failed", "error"):
#             raise RuntimeError(
#                 f"Speech generation failed: {task_data}"
#             )

#     if not audio_url:
#         raise TimeoutError(
#             "Audio was not ready after 2 minutes."
#         )

#     # Download generated audio
#     audio_response = requests.get(
#         audio_url,
#         timeout=60
#     )

#     audio_response.raise_for_status()

#     # Save audio
#     output_path.write_bytes(audio_response.content)

#     print(f"Speech saved: {output_path}")

#     return str(output_path.resolve())


import subprocess
import sys
from pathlib import Path


# --------------------------------------------------
# PIPER JARVIS CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).parent

MODEL_PATH = BASE_DIR / "models" / "jarvis" / "en_GB-jarvis-high.onnx"

CONFIG_PATH = BASE_DIR / "models" / "jarvis" / "en_GB-jarvis-high.onnx.json"
# Speech speed (higher = slower)
LENGTH_SCALE = 1.60


# --------------------------------------------------
# GENERATE SPEECH
# --------------------------------------------------


def generate_speech(text, output_file="tutor_response.wav"):

    if not text or not text.strip():
        raise ValueError("Speech text cannot be empty.")

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"JARVIS model not found: {MODEL_PATH}")

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"JARVIS configuration not found: {CONFIG_PATH}")

    output_path = Path(output_file)

    if not output_path.is_absolute():
        output_path = BASE_DIR / output_path

    # Piper generates WAV, not MP3
    if output_path.suffix.lower() != ".wav":
        output_path = output_path.with_suffix(".wav")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    print("JARVIS is preparing his voice...")

    command = [
        sys.executable,
        "-m",
        "piper",
        "-m",
        str(MODEL_PATH),
        "-c",
        str(CONFIG_PATH),
        "--length-scale",
        str(LENGTH_SCALE),
        "-f",
        str(output_path),
    ]

    try:
        subprocess.run(
            command,
            input=text.strip(),
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=True,
        )

    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"JARVIS speech generation failed:\n{error.stderr}"
        ) from error

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("JARVIS did not generate an audio file.")

    print(f"JARVIS audio saved: {output_path}")

    return str(output_path.resolve())
