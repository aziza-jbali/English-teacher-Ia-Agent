
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("VOISPARK_API_KEY")

if not API_KEY:
    raise ValueError("API key missing from .env")

url = "https://api.voispark.com/api/v2/voices"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

params = {
    "search": "JARVIS",
    "visibility": "public",
    "operation": "tts",
    "limit": 100
}

response = requests.get(
    url,
    headers=headers,
    params=params,
    timeout=30
)

print("HTTP status:", response.status_code)

result = response.json()
print("API message:", result.get("message"))

if response.ok and result.get("code") == 0:
    voices = result["data"]["voices"]

    if not voices:
        print("No matching voices found.")

    for voice in voices:
        print("\n-------------------------")
        print("Name:", voice.get("name"))
        print("Voice ID:", voice.get("id"))
        print("Description:", voice.get("description"))
        print("Supported models:", voice.get("mappings"))

else:
    print("API ERROR:", result)
