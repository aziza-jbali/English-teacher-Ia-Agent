"""Gemini (background JSON jobs) and Groq (the tutor's reply)."""
import json
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from groq import APIConnectionError, APIStatusError, Groq

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

if not groq_api_key:
    raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")

FAST_MODEL = "gemini-3.1-flash-lite"
GROQ_MODEL = "qwen/qwen3.8-27b"
# Used when GROQ_MODEL is rate limited or unavailable. Same API key.
GROQ_BACKUP_MODEL = "openai/gpt-oss-120b"

GEMINI_ATTEMPTS = 5
RETRYABLE = ("503", "504", "429", "500", "UNAVAILABLE", "DEADLINE_EXCEEDED")

_gemini = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(timeout=60_000),
)

_groq = Groq(api_key=groq_api_key)


def ask_gemini(prompt, system=None):
    """Send one prompt to Gemini and return its reply as a dict, or None."""

    config = types.GenerateContentConfig(
        system_instruction=system,
        response_mime_type="application/json",
    )
    start = time.time()

    for attempt in range(GEMINI_ATTEMPTS):
        try:
            response = _gemini.models.generate_content(
                model=FAST_MODEL, contents=prompt, config=config
            )
            print(f"[TIMING] {FAST_MODEL}: {time.time() - start:.1f}s")
            return parse_json_object(response.text)

        except Exception as error:
            retryable = any(code in str(error) for code in RETRYABLE)

            if not retryable or attempt == GEMINI_ATTEMPTS - 1:
                raise

            wait = 2 ** attempt
            print(f"[Gemini busy, retrying in {wait}s...]")
            time.sleep(wait)


def parse_json_object(content):
    """Parse a JSON object, tolerating surrounding whitespace/fences."""

    if not isinstance(content, str) or not content.strip():
        return None

    content = content.strip()

    try:
        data = json.loads(content)
        return data if isinstance(data, dict) else None

    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", content, flags=re.DOTALL)

    if not match:
        return None

    try:
        data = json.loads(match.group(0))
        return data if isinstance(data, dict) else None

    except json.JSONDecodeError:
        return None


def _call_groq(groq_client, model, messages):
    start = time.time()

    print(f"[LLM CALL] Generating tutor response with {model}...")

    response = groq_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.4,
        max_completion_tokens=1500,
        # Both models think silently at "medium" by default, which is slower.
        reasoning_effort="low",
    )

    print(f"[TIMING] {model}: {time.time() - start:.1f}s")

    return response.choices[0].message.content or ""


def generate_tutor_response(messages):
    """
    Generate the main tutor response using Groq.
    Switch to the backup model at once if the main one is unavailable.
    """

    try:
        # No SDK retries here: they can wait up to a minute on a rate limit.
        return _call_groq(
            _groq.with_options(max_retries=0), GROQ_MODEL, messages
        )

    except (APIConnectionError, APIStatusError) as error:
        status = getattr(error, "status_code", None)

        # 404: model withdrawn. 413 and 429: over the token or request limit.
        if status is not None and status not in (404, 408, 413, 429) and status < 500:
            raise

        print(f"[Groq] {GROQ_MODEL} unavailable ({status}); using the backup.")

    return _call_groq(_groq, GROQ_BACKUP_MODEL, messages)
