
import os
import time
import requests
import webbrowser
from pathlib import Path
from dotenv import load_dotenv

# Load settings from the project .env file
load_dotenv(Path(__file__).with_name(".env"))

API_KEY = os.getenv("VOISPARK_API_KEY")
VOICE_ID = os.getenv(
    "VOISPARK_VOICE_ID",
    "1dfe1969-8f9f-46f4-9fc0-4375fdd6b62f"
)
MODEL_ID = os.getenv(
    "VOISPARK_MODEL_ID",
    "elevenlabs/eleven_multilingual_v2"
)

if not API_KEY:
    raise ValueError("VOISPARK_API_KEY is missing from .env")

BASE_URL = "https://api.voispark.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

text = (
    "Good morning AZIZA allowed my introduce my self I am jarvis your virtual asisstant . All systems are online. "
    "I am ready to assist you. "
    "Welcome back."
)

print("Connecting to VoiSpark...")
# response = requests.post(
#     f"{BASE_URL}/tts/generate",
#     headers=HEADERS,
    
# json={
#     "voice_id": VOICE_ID,
#     "model_id": MODEL_ID,
#     "text": text,
#     "configs": {
#         "speed": 0.85
#     },
#     "sync": False
# }

#     timeout=60
# )

response = requests.post(
    f"{BASE_URL}/tts/generate",
    headers=HEADERS,
    json={
        "voice_id": VOICE_ID,
        "model_id": MODEL_ID,
        "text": text,
        "configs": {
            "speed": 0.85
        },
        "sync": False
    },
    timeout=60
)

response.raise_for_status()
result = response.json()

if result.get("code") != 0:
    raise RuntimeError(f"VoiSpark error: {result}")

task_id = result["data"]["task_id"]
print("Speech generation started. Waiting...")

# Check the task until audio is ready
audio_url = None

for attempt in range(60):
    time.sleep(2)

    task_response = requests.get(
        f"{BASE_URL}/tts/task/{task_id}",
        headers=HEADERS,
        timeout=30
    )
    task_response.raise_for_status()
    task_result = task_response.json()

    if task_result.get("code") != 0:
        raise RuntimeError(f"Task error: {task_result}")

    task_data = task_result.get("data") or {}
    status = task_data.get("status")

    print("Status:", status)

    if status == "success":
        audio_url = (task_data.get("details") or {}).get("url")
        break

    if status in ("failed", "error"):
        raise RuntimeError(f"Speech generation failed: {task_data}")

if not audio_url:
    raise TimeoutError("Audio was not ready after 2 minutes.")

# Download the generated audio
audio_response = requests.get(audio_url, timeout=60)
audio_response.raise_for_status()

output_path = Path(__file__).with_name("jarvis_test.mp3")
output_path.write_bytes(audio_response.content)

print(f"\nJARVIS audio saved: {output_path}")
print("Opening audio...")

os.startfile(str(output_path))
