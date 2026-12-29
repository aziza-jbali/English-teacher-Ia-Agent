"""One tutor turn, from the learner's message to the reply."""
import re
from concurrent.futures import ThreadPoolExecutor

from jarvis.learning import learn_from_turn
from jarvis.lessons import build_lesson_context, save_lesson_vocabulary
from jarvis.llm import generate_tutor_response
from jarvis.memory import (
    create_conversation_session,
    end_conversation_session,
    get_connection,
    get_learning_stats,
    get_vocabulary,
    init_db,
    record_review_result,
    save_message,
)
from jarvis.prompts import JOKE_MODES, SYSTEM_PROMPT
from jarvis.reviews import (
    build_mistake_memory,
    build_recurring_mistake_memory,
    evaluate_review_answer,
    extract_review_answer,
    find_due_reviews,
    find_mistake_by_id,
    wants_to_pause_reviews,
    wants_to_start_reviews,
)
from jarvis.state import (
    get_active_review_id,
    get_joke_mode,
    init_tutor_state,
    is_review_session_active,
    save_conversation_topic,
    set_active_review_id,
    set_mood,
    set_review_session_active,
)
from jarvis.topics import (
    build_conversation_topic_context,
    build_historical_learning_context,
    build_semantic_vocabulary_context,
    update_conversation_topic,
    with_time_limit,
)

# One worker, so learning from each turn is saved in conversation order.
_background = ThreadPoolExecutor(max_workers=1, thread_name_prefix="learning")

REVIEW_PAUSED = (
    "\nREVIEW SESSION PAUSED:\n"
    "The learner has chosen to pause reviews. Respect this choice. "
    "Do not display a review or reminder. Continue the conversation "
    "normally. Keep any unfinished review saved for later.\n"
)

REVIEW_STARTED = (
    "\nREVIEW SESSION STARTED OR RESUMED:\n"
    "The learner explicitly asked to start or resume reviews. "
    "Python will provide the pending review or select a due review "
    "after the normal answer. Do not create a review yourself.\n"
)

REVIEW_AUTO_PAUSED = (
    "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
    "The latest message is ordinary conversation, not a review "
    "answer. Answer it naturally. Do not score, display, or "
    "remind the learner about the pending review. Preserve it "
    "for a later explicit resume request.\n"
)

APPLICATION_RULE = (
    "APPLICATION RULE:\n"
    "Do not generate review markers, reminders, or scheduled quiz "
    "questions. Python alone manages reviews. Answer the user's "
    "latest message first. Never claim a review was scored unless "
    "the application explicitly provides that result."
)

MOODS = ("neutral", "happy", "sad", "worried", "angry")

# Fixed replies to review answers, in the three-heading reply format.
NO_ACTIVE_REVIEW = (
    "English correction:\n"
    "There is no active review to score.\n\n"
    "Why / More natural English:\n"
    "Resume your review session first so I can retrieve the "
    "pending sentence.\n\n"
    "Answer:\n"
    "Type 'resume review' to continue."
)

REVIEW_CORRECT = (
    "English correction:\n"
    "Your review answer is correct.\n\n"
    "Why / More natural English:\n"
    "Your answer correctly applies the saved correction and "
    "preserves the intended meaning.\n\n"
    "Answer:\n"
    "Well done! Your review result has been saved."
)

REVIEW_INCORRECT = (
    "English correction:\n"
    "Your answer has not matched the saved correction yet.\n\n"
    "Why / More natural English:\n"
    "Please check the target structure and keep the original "
    "meaning. I will not mark the review complete until "
    "the answer is correct.\n\n"
    "Answer:\n"
    "Please try the same sentence again:\n"
    "“{sentence}”\n"
    "Begin your answer with: "
    "'My answer to the review is:'"
)

REVIEW_NOT_SCORED = (
    "English correction:\n"
    "I could not reliably evaluate and save this attempt.\n\n"
    "Why / More natural English:\n"
    "Your answer has not been marked correct or incorrect. "
    "The same review remains active.\n\n"
    "Answer:\n"
    "Please submit your answer again using: "
    "'My answer to the review is:'"
)

REVIEW_QUESTION = (
    "\n\n{intro}: How would you correct this sentence?\n"
    "“{sentence}”\n"
    "When you are ready, begin your answer with: "
    "'My answer to the review is:'"
)


def initialize_tutor_session():
    """Prepare the database and create a conversation session."""

    init_db()
    init_tutor_state()

    session_id = create_conversation_session()

    # A new live session starts without inheriting the previous
    # session's active conversation topic.
    save_conversation_topic(None, [])
    set_mood("neutral")

    return session_id


def get_session_chat_history(session_id, limit=30):
    """Return only the current session's messages in chronological order."""

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT role, content
            FROM conversations
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (session_id, limit),
        ).fetchall()

    return list(reversed(rows))


def save_user_message(message, session_id):
    """
    Save the learner's message and return its ID. When the last turn failed
    and the same message is sent again, reuse the row that is already there.
    """

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, role, content
            FROM conversations
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (session_id,),
        ).fetchone()

    if row and row[1] == "user" and row[2] == message:
        return row[0]

    return save_message("user", message, session_id=session_id)


def learn_lesson_words(lesson):
    """Save the lesson's words after any learning that is still waiting."""

    _background.submit(save_lesson_vocabulary, lesson)


def score_review_answer(review_answer):
    """Grade an answer to the active review and return the fixed reply."""

    review_id = get_active_review_id()

    if review_id is None:
        return NO_ACTIVE_REVIEW

    set_review_session_active(True)
    mistake = find_mistake_by_id(review_id)

    if mistake is None:
        set_active_review_id(None)
        return NO_ACTIVE_REVIEW

    correct, _ = evaluate_review_answer(review_answer, mistake)

    if correct is None or not record_review_result(review_id, correct):
        return REVIEW_NOT_SCORED

    if not correct:
        # The same review stays active for another try.
        return REVIEW_INCORRECT.format(sentence=mistake[1])

    set_active_review_id(None)
    return REVIEW_CORRECT


def next_review_question(start_requested):
    """Return the review question to add to the reply, or an empty string."""

    if not is_review_session_active():
        return ""

    review_id = get_active_review_id()

    if review_id is not None:
        pending = find_mistake_by_id(review_id) if start_requested else None

        if pending is None:
            return ""

        return REVIEW_QUESTION.format(
            intro="Resuming your pending review", sentence=pending[1]
        )

    due_reviews = find_due_reviews(limit=1)

    if not due_reviews:
        return ""

    set_active_review_id(due_reviews[0][0])

    return REVIEW_QUESTION.format(
        intro="Quick review", sentence=due_reviews[0][1]
    )


def split_mood(reply):
    """Remove the model's "Mood:" line and return (reply, mood)."""

    pattern = r"(?im)^[\s*_#-]*mood\s*[*_]*\s*:\s*[*_]*\s*([a-z]*).*$"
    found = re.findall(pattern, reply)
    mood = found[-1].lower() if found else "neutral"

    return (
        re.sub(pattern, "", reply).strip(),
        mood if mood in MOODS else "neutral",
    )


def build_system_prompt(topic, history, vocabulary, lesson, review_note):
    """Add everything known about the learner to the tutor's instructions."""

    stats = get_learning_stats()

    progress = (
        "\nLEARNING STATISTICS:\n"
        f"Saved mistakes: {stats['total_mistakes']}\n"
        f"Correct review answers: {stats['correct_answers']}\n"
        f"Incorrect review answers: {stats['wrong_answers']}\n"
        f"Reviews due: {stats['due_reviews']}\n"
        f"Review session active: {is_review_session_active()}\n"
    )

    return "\n\n".join([
        SYSTEM_PROMPT,
        JOKE_MODES.get(get_joke_mode(), ""),
        build_mistake_memory(),
        build_recurring_mistake_memory(),
        progress,
        topic,
        history,
        vocabulary,
        lesson,
        review_note,
        APPLICATION_RULE,
    ])


def respond(message, session_id):
    """
    Answer one message and return the reply, or None for an empty message.
    Errors are raised, so the interface can show them.
    """

    message = message.strip()

    if not message:
        return None

    review_answer = extract_review_answer(message)

    if review_answer is not None:
        # Python grades and answers reviews. Groq is not called.
        if wants_to_pause_reviews(message):
            set_review_session_active(False)
        elif wants_to_start_reviews(message):
            set_review_session_active(True)

        reply = score_review_answer(review_answer)
        save_message("user", message, session_id=session_id)
        reply = (reply + next_review_question(False)).strip()
        save_message("assistant", reply, session_id=session_id)
        return reply

    # ---------------- Review control ----------------

    pause_requested = wants_to_pause_reviews(message)
    start_requested = wants_to_start_reviews(message)
    review_note = ""

    if pause_requested:
        set_review_session_active(False)
        review_note = REVIEW_PAUSED

    elif start_requested:
        set_review_session_active(True)
        review_note = REVIEW_STARTED

    elif is_review_session_active() and get_active_review_id() is not None:
        # An ordinary message pauses the review without scoring it.
        set_review_session_active(False)
        review_note = REVIEW_AUTO_PAUSED

    # ---------------- Message and context ----------------

    user_message_id = save_user_message(message, session_id)
    history = get_session_chat_history(session_id, limit=30)

    is_review_control = pause_requested or start_requested
    topic = {}
    topic_context = history_context = vocabulary_context = lesson_context = ""

    if not is_review_control:
        topic = update_conversation_topic(history, message_id=user_message_id)
        topic_context = build_conversation_topic_context(topic)
        history_context = build_historical_learning_context(
            topic=topic.get("main_topic"),
            current_message_id=user_message_id,
            limit=6,
        )
        vocabulary_context = with_time_limit(
            build_semantic_vocabulary_context,
            text=message,
            topic=topic.get("main_topic"),
            subtopics=topic.get("subtopics", []),
            limit=5,
        ) or ""
        lesson_context = build_lesson_context()

    messages = [{
        "role": "system",
        "content": build_system_prompt(
            topic_context, history_context, vocabulary_context, lesson_context,
            review_note,
        ),
    }]

    if start_requested:
        # Do not send old review conversations when starting or resuming.
        messages.append({"role": "user", "content": message})
    else:
        messages.extend(
            {"role": role, "content": content}
            for role, content in history[-10:]
            if role in ("user", "assistant")
        )

    # ---------------- Reply ----------------

    reply, mood = split_mood(generate_tutor_response(messages))
    set_mood(mood)
    reply = (reply + next_review_question(start_requested)).strip()

    assistant_message_id = save_message(
        "assistant", reply, session_id=session_id
    )

    if not is_review_control:
        _background.submit(
            learn_from_turn,
            message,
            reply,
            current_topic=topic.get("main_topic"),
            subtopics=topic.get("subtopics", []),
            user_message_id=user_message_id,
            assistant_message_id=assistant_message_id,
            session_id=session_id,
        )

    return reply


def main():
    """Run the tutor in the terminal, without voice."""

    session_id = initialize_tutor_session()

    print("\nEnglish Tutor is ready! Type 'exit' to close it.")
    print(f"Vocabulary learned so far: {len(get_vocabulary())}")

    review_id = get_active_review_id()
    pending = find_mistake_by_id(review_id) if review_id is not None else None

    if pending:
        print(f'\nYou have an unfinished review:\n"{pending[1]}"')
        print("Type 'resume review' to continue it.")

    while True:
        message = input("\nYou: ").strip()

        if message.lower() == "exit":
            end_conversation_session(session_id)
            print("Goodbye! Your conversation has been saved.")
            break

        try:
            reply = respond(message, session_id)
        except Exception as error:
            print("An error occurred:", error)
            continue

        if reply:
            print("\nTutor:", reply)


if __name__ == "__main__":
    main()
