"""
Safe tests for lessons, resending after an error, and the "New word" card.

Run from the project folder:
    python -m tests.test_lessons

Uses a temporary database and fake AI replies. No network, no real data.
"""

import tempfile
from pathlib import Path

from jarvis import lesson_reader, lessons, memory, state, topics, tutor


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print(f"[PASS] {message}")


def raises(function, *args):
    try:
        function(*args)
    except Exception:
        return True
    return False


WORD = {"item_type": "expression", "meaning_en": "to start talking",
        "meaning_ar": "كسر الجمود", "example": "A joke breaks the ice.",
        "topic": "Conversation"}
LESSON = {
    "vocabulary": [{**WORD, "term": f"break the ice {n}"} for n in range(12)]
    + [{"term": "no meaning"}, "broken"],
    "grammar": [{"name": "Past simple", "rule": "Use it for finished actions."}],
}
REPLY = ("English correction:\nYour English is already correct. Well done!\n\n"
         "Why / More natural English:\nNo correction is needed.\n\nAnswer:\nHello!")


def main():
    with tempfile.TemporaryDirectory(prefix="lesson_test_") as folder:
        memory.DB_PATH = Path(folder) / "test.db"
        memory.generate_embedding = lambda term: [1.0, 0.0, 0.0]
        lesson_reader.ask_gemini = lambda prompt: LESSON
        lessons.extract_items = lesson_reader.extract_items
        topics.ask_gemini = lambda *args, **kwargs: None
        tutor.learn_from_turn = lambda *args, **kwargs: None
        prompts = []

        def reply(messages):
            prompts.append(messages)
            return REPLY

        tutor.generate_tutor_response = reply
        session = tutor.initialize_tutor_session()

        print("\n=== Lessons ===")
        tutor.respond("Hello there", session)
        check("CURRENT LESSON" not in prompts[-1][0]["content"], "No lesson, no lesson context")

        text = lesson_reader.read_upload("Unit 1: كسر".encode("utf-8-sig"), "My Unit.TXT")
        check(text == "Unit 1: كسر", "An uploaded TXT file is read")
        lesson = lessons.learn_lesson(text, "My Unit.TXT")
        check(len(lesson["words"]) == 10, "At most 10 complete words are kept")

        tutor.respond("Teach me my lesson", session)
        system = prompts[-1][0]["content"]
        check("break the ice 0" in system and "Past simple" in system,
              "The tutor sees the lesson's words and grammar")

        tutor.learn_lesson_words(lesson)
        tutor._background.submit(int).result()
        saved = [row for row in memory.get_vocabulary() if row[8] == "Lesson"]
        check(len(saved) == 10, "All lesson words reach long-term memory")

        lesson_reader.ask_gemini = lambda prompt: {"vocabulary": [], "grammar": []}
        check(raises(lessons.learn_lesson, "text", "Empty"), "An empty result is an error")
        check(raises(lessons.learn_lesson, "  ", "Scan"), "A lesson without text is an error")
        check(lessons.get_current_lesson()["title"] == "My Unit.TXT",
              "A failed lesson keeps the previous one")

        lessons.clear_current_lesson()
        check(lessons.build_lesson_context() == "", "The lesson can be cleared")

        print("\n=== Resending after an error ===")

        def fail(messages):
            raise RuntimeError("Groq is down")

        def count(message):
            with memory.get_connection() as connection:
                return connection.execute(
                    "SELECT COUNT(*) FROM conversations WHERE content = ?", (message,)
                ).fetchone()[0]

        tutor.generate_tutor_response = fail
        check(raises(tutor.respond, "I like tea", session), "The error reaches the interface")
        tutor.generate_tutor_response = reply
        tutor.respond("I like tea", session)
        check(count("I like tea") == 1, "A resent message is stored once")
        tutor.respond("I like tea", session)
        check(count("I like tea") == 2, "Repeating an answered message stores it again")

        print("\n=== Mood and jokes ===")
        for line, mood in (("Mood: sad", "sad"), ("**Mood:** Happy", "happy"),
                           ("Mood: confused", "neutral"), ("", "neutral")):
            tutor.generate_tutor_response = lambda messages: f"{REPLY}\n\n{line}"
            answer = tutor.respond(f"Hello {line}", session)
            check("mood" not in answer.lower() and state.get_mood() == mood,
                  f"{line or 'No mood line'!r} is hidden and read as {mood}")
        tutor.generate_tutor_response = reply
        for mode, text in (("Off", "JOKING MODE: OFF"), ("Lots", "JOKING MODE: LOTS")):
            state.set_joke_mode(mode)
            tutor.respond(f"Hi {mode}", session)
            check(text in prompts[-1][0]["content"], f"Joking mode {mode} reaches the tutor")
        state.set_joke_mode("Some")
        tutor.respond("Hi some", session)
        check("JOKING MODE" not in prompts[-1][0]["content"], "Some keeps the normal tone")

        print("\n=== New word ===")
        check(memory.get_latest_session_word(session) is None,
              "Lesson words are not shown as new words of the conversation")
        memory.save_vocabulary("cut corners", "idiom", "يختصر", meaning_en="do badly",
                               session_id=session)
        check(memory.get_latest_session_word(session) == ("cut corners", "do badly", "يختصر"),
              "The newest word of the session is found")
        other = memory.create_conversation_session()
        check(memory.get_latest_session_word(other) is None, "Other sessions do not see it")

    print("\nAll lesson tests passed.")


if __name__ == "__main__":
    main()
