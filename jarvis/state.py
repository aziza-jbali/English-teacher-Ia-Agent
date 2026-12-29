"""Small persistent state: the current topic and the active review."""
import json

from jarvis.memory import get_connection


def init_tutor_state():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tutor_state (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO tutor_state (key, value)
            VALUES ('active_review_id', '')
        """)

        connection.execute("""
            INSERT OR IGNORE INTO tutor_state (key, value)
            VALUES ('review_session_active', '0')
        """)


def get_state_value(key, default=""):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT value FROM tutor_state WHERE key = ?",
            (key,),
        ).fetchone()

    return row[0] if row else default


def set_state_value(key, value):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO tutor_state (key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """, (key, str(value)))


def get_conversation_topic():
    main_topic = get_state_value("main_topic", "")
    subtopics = get_state_value("subtopics", "[]")

    try:
        subtopics = json.loads(subtopics)
    except (json.JSONDecodeError, TypeError):
        subtopics = []

    if not isinstance(subtopics, list):
        subtopics = []

    return {
        "main_topic": main_topic or None,
        "subtopics": subtopics,
    }


def save_conversation_topic(main_topic, subtopics):
    set_state_value("main_topic", main_topic or "")
    set_state_value("subtopics", json.dumps(subtopics or []))


def get_active_review_id():
    value = get_state_value("active_review_id", "")

    if not value:
        return None

    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def set_active_review_id(review_id):
    value = "" if review_id is None else str(int(review_id))
    set_state_value("active_review_id", value)


def get_joke_mode():
    return get_state_value("joke_mode", "Some")


def set_joke_mode(mode):
    set_state_value("joke_mode", mode)


def get_mood():
    """How the learner felt in the latest message."""
    return get_state_value("mood", "neutral")


def set_mood(mood):
    set_state_value("mood", mood)


def is_review_session_active():
    return get_state_value("review_session_active", "0") == "1"


def set_review_session_active(active):
    set_state_value(
        "review_session_active",
        "1" if active else "0",
    )
