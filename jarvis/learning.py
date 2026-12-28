"""Background learning: save vocabulary and mistakes after each reply."""
import json

from jarvis.llm import ask_gemini
from jarvis.memory import (
    ALLOWED_ITEM_TYPES,
    get_mistakes,
    save_mistake,
    save_vocabulary,
)
from jarvis.prompts import ANALYSIS_PROMPT
from jarvis.reviews import normalize, normalize_review_answer


def validate_mistake(data):
    """Return the detected mistake if it is complete and genuine, else None."""

    if not isinstance(data, dict) or data.get("has_mistake") is not True:
        return None

    for field in (
        "original_sentence",
        "correction",
        "explanation",
        "category",
    ):
        if not isinstance(data.get(field), str) or not data[field].strip():
            return None

    # Ignore differences in capitals, spacing or punctuation only: they are
    # typing slips, or Whisper's punctuation rather than the learner's.
    if (
        normalize_review_answer(data["original_sentence"])
        == normalize_review_answer(data["correction"])
    ):
        return None

    return data


def save_mistake_if_new(mistake):
    """Save a genuine mistake unless its normalized pair already exists."""

    try:
        target_original = normalize(mistake["original_sentence"])
        target_correction = normalize(mistake["correction"])

        if not target_original or not target_correction:
            return False

        for row in get_mistakes():

            if (
                normalize(row[1]) == target_original
                and normalize(row[2]) == target_correction
            ):
                print("[DEBUG] This mistake is already saved.")
                return False

        save_mistake(
            mistake["original_sentence"].strip(),
            mistake["correction"].strip(),
            mistake["explanation"].strip(),
            mistake["category"].strip(),
        )

        print("[DEBUG] New English mistake saved.")

        return True

    except Exception as error:
        print("[DEBUG] Could not save English mistake:", error)
        return False


def save_vocabulary_items(vocabulary, source, message_id=None, session_id=None):
    """Validate and save up to 5 extracted items from one message."""

    if not isinstance(vocabulary, list):
        print("[Vocabulary skipped] Invalid vocabulary format.")
        return

    for item in vocabulary[:5]:

        if not isinstance(item, dict):
            print(f"[Vocabulary skipped] Invalid item structure: {item!r}")
            continue

        if item.get("item_type") not in ALLOWED_ITEM_TYPES:
            print(
                f"[Vocabulary skipped] Invalid item type: "
                f"{item.get('item_type')}"
            )
            continue

        if not all(item.get(field) for field in ("term", "meaning_ar")):
            print("[Vocabulary skipped] Missing required fields.")
            continue

        try:
            save_vocabulary(
                term=item["term"],
                item_type=item["item_type"],
                meaning_ar=item["meaning_ar"],
                definition_en=item.get("definition_en"),
                example=item.get("example"),
                synonyms=item.get("synonyms"),
                topic=item.get("topic"),
                source=source,
                grammatical_class=item.get("grammatical_class"),
                meaning_en=item.get("meaning_en"),
                message_id=message_id,
                session_id=session_id,
            )
        except Exception as error:
            print(f"[Vocabulary save error] {item['term']}: {error}")


def learn_from_turn(
    message,
    answer,
    current_topic=None,
    subtopics=None,
    user_message_id=None,
    assistant_message_id=None,
    session_id=None,
):
    """
    Save vocabulary and any genuine mistake from one finished turn.
    Runs in the background with a single Gemini call, so it must not
    raise or use Streamlit.
    """

    try:
        turn = json.dumps(
            {
                "conversation_topic": current_topic or "Unknown",
                "subtopics": subtopics or [],
                "learner_message": message,
                "tutor_message": answer,
            },
            ensure_ascii=False,
        )

        data = ask_gemini(turn, system=ANALYSIS_PROMPT)

        if not data:
            print("[Learning skipped] Response is not a JSON object.")
            return

        # Mistakes first: they need no embedding calls.
        mistake = validate_mistake(data.get("mistake"))

        if mistake:
            save_mistake_if_new(mistake)

        save_vocabulary_items(
            data.get("learner_vocabulary", []),
            "Learner",
            user_message_id,
            session_id,
        )
        save_vocabulary_items(
            data.get("tutor_vocabulary", []),
            "Tutor",
            assistant_message_id,
            session_id,
        )

    except Exception as error:
        print(f"[Background learning error] {error}")
