"""Topic detection and the topic, history and vocabulary context for a reply."""
from concurrent.futures import ThreadPoolExecutor

from jarvis.llm import ask_gemini
from jarvis.memory import (
    get_learning_history,
    hybrid_retrieve_vocabulary,
    normalize_topic,
    save_learning_event,
)
from jarvis.state import get_conversation_topic, save_conversation_topic

# Seconds a reply may wait for topic detection, and again for the vocabulary
# search. The limit is applied here, not as an HTTP timeout, so Gemini's own
# retries cannot extend it.
LOOKUP_TIMEOUT = 4
_lookups = ThreadPoolExecutor(max_workers=4, thread_name_prefix="lookup")


def with_time_limit(function, *args, **kwargs):
    """Return the function's result, or None if it takes too long."""

    try:
        return _lookups.submit(function, *args, **kwargs).result(LOOKUP_TIMEOUT)
    except TimeoutError:
        print(f"[Slow] {function.__name__}: no result after {LOOKUP_TIMEOUT}s.")
        return None


def detect_conversation_topic(history, current_topic=None):
    """
    Detect the main topic from recent conversation context.
    Distinguish topic continuation from a genuine topic change.
    """

    if not history:
        return None

    conversation = "\n".join(
        f"{role}: {content}"
        for role, content in history[-10:]
        if role in ("user", "assistant")
    )

    prompt = f"""
You are a conversation topic detection engine.

Analyze the recent conversation and identify what the user
is currently talking about.

Previous known topic:
{current_topic or "None"}

Recent conversation:
{conversation}

RULES:

1. Identify the user's current main topic.
2. Identify up to 5 relevant subtopics.
3. Use the conversation context to understand short messages
   such as "How does it work?" or "What about that?".
4. If the user continues discussing the previous topic,
   preserve that topic.
5. If the user clearly changes subjects, identify the new topic.
6. Do not confuse a technical example with the main topic.
7. Do not invent topics unsupported by the conversation.
8. If the topic is unclear, return "Unknown".
9. Set is_continuation to true only when the current topic
   continues the previous topic.
10. Confidence must be between 0 and 1.

Return ONLY valid JSON:

{{
    "main_topic": "PID Control",
    "subtopics": ["Siemens PLC", "Process Automation"],
    "is_continuation": true,
    "confidence": 0.94
}}
"""

    try:
        data = ask_gemini(prompt)

        if not isinstance(data, dict):
            return None

        main_topic = data.get("main_topic")
        subtopics = data.get("subtopics")
        continuation = data.get("is_continuation")
        confidence = data.get("confidence")

        if not isinstance(main_topic, str) or not main_topic.strip():
            return None

        if not isinstance(subtopics, list):
            return None

        if not isinstance(continuation, bool):
            return None

        if (
            not isinstance(confidence, (int, float))
            or isinstance(confidence, bool)
            or not 0 <= confidence <= 1
        ):
            return None

        return {
            "main_topic": main_topic.strip(),
            "subtopics": [
                item.strip()
                for item in subtopics[:5]
                if isinstance(item, str) and item.strip()
            ],
            "is_continuation": continuation,
            "confidence": float(confidence),
        }

    except Exception as error:
        print(f"[Topic detection error] {error}")
        return None


def update_conversation_topic(history, message_id=None):
    """Detect the active topic and persist its dynamic graph/timeline links."""

    previous_topic = get_conversation_topic()
    previous_main_topic = previous_topic.get("main_topic")
    previous_subtopics = previous_topic.get("subtopics", [])

    if not isinstance(previous_subtopics, list):
        previous_subtopics = []

    topic_result = with_time_limit(
        detect_conversation_topic,
        history,
        current_topic=previous_main_topic,
    )

    # Low-confidence detection must never overwrite a reliable topic context.
    if (
        not topic_result
        or topic_result["confidence"] < 0.65
        or topic_result["main_topic"].strip().casefold() == "unknown"
    ):
        print(
            "[DEBUG] Topic detection was uncertain. "
            "Keeping the previous topic."
        )
        return get_conversation_topic()

    detected_subtopics = topic_result.get("subtopics", [])
    if not isinstance(detected_subtopics, list):
        detected_subtopics = []

    if topic_result["is_continuation"] and previous_main_topic:
        # Continuation: keep the existing canonical parent topic.
        main_topic = normalize_topic(previous_main_topic)
        candidate_subtopics = previous_subtopics + detected_subtopics
        print("[DEBUG] Continuing existing conversation topic.")
    else:
        # Genuine topic change: normalize only the selected topic. This avoids
        # creating an unused topic node from an alternative detector label.
        main_topic = normalize_topic(topic_result["main_topic"])
        candidate_subtopics = detected_subtopics
        print("[DEBUG] New conversation topic detected.")

    if not main_topic:
        return get_conversation_topic()

    # Resolve aliases/canonical names and remove duplicates dynamically.
    canonical_subtopics = []
    seen_subtopics = {main_topic.strip().casefold()}
    for item in candidate_subtopics:
        if not isinstance(item, str) or not item.strip():
            continue
        canonical = normalize_topic(item)
        if not canonical:
            continue
        key = canonical.strip().casefold()
        if key not in seen_subtopics:
            seen_subtopics.add(key)
            canonical_subtopics.append(canonical)

    subtopics = canonical_subtopics[-10:]

    topic_changed = (
        not previous_main_topic
        or main_topic.strip().casefold()
        != previous_main_topic.strip().casefold()
    )

    if topic_changed:
        # A topic already present in the learner's timeline is a revisit, not
        # a first-ever start. Keep both event types in the same timeline.
        main_key = main_topic.strip().casefold()
        prior_starts = get_learning_history(
            topic=main_topic,
            event_type="topic_started",
            limit=1,
        )
        prior_revisits = get_learning_history(
            topic=main_topic,
            event_type="topic_revisited",
            limit=1,
        )
        previously_encountered = any(
            str(row[5] or "").strip().casefold() == main_key
            for row in (prior_starts + prior_revisits)
        )

        save_learning_event(
            event_type="topic_revisited" if previously_encountered else "topic_started",
            message_id=message_id,
            topic=main_topic,
            context={"source": "topic_detection"},
        )

    # save_learning_event automatically creates the parent_child graph edge
    # for each (main_topic, subtopic) pair in memory.py.
    previous_subtopic_keys = set()
    if not topic_changed:
        previous_subtopic_keys = {
            str(item).strip().casefold()
            for item in previous_subtopics
            if str(item).strip()
        }

    for subtopic in subtopics:
        key = subtopic.strip().casefold()
        if key in previous_subtopic_keys:
            continue

        save_learning_event(
            event_type="subtopic_encountered",
            message_id=message_id,
            topic=main_topic,
            subtopic=subtopic,
            context={"source": "topic_detection"},
        )
        previous_subtopic_keys.add(key)

    save_conversation_topic(main_topic, subtopics)
    return get_conversation_topic()


def build_conversation_topic_context(topic_data):
    """Format the saved conversation topic for the tutor."""

    if not topic_data or not topic_data.get("main_topic"):
        return ""

    main_topic = topic_data["main_topic"]
    subtopics = topic_data.get("subtopics", [])

    if not isinstance(subtopics, list):
        subtopics = []

    lines = [
        "CURRENT CONVERSATION TOPIC:",
        f"Main topic: {main_topic}",
    ]

    if subtopics:
        lines.append(
            "Related subtopics: " + ", ".join(subtopics)
        )

    lines.extend([
        "",
        "TOPIC CONTINUITY RULES:",
        "- Understand the latest message in the context of this topic.",
        "- Short follow-up questions may refer to earlier messages.",
        "- Do not treat every new message as an unrelated topic.",
        "- Preserve the main topic unless the learner clearly changes subjects.",
        "- Use relevant vocabulary from this topic when appropriate.",
    ])

    return "\n".join(lines)


def build_historical_learning_context(topic, current_message_id=None, limit=6):
    """Retrieve earlier timeline events for a topic without repeating this message."""

    if not topic:
        return ""

    try:
        rows = get_learning_history(topic=topic, limit=50)
        topic_key = str(topic).strip().casefold()
        selected = []
        seen = set()

        for row in rows:
            # get_learning_history preserves this row shape:
            # id, event_type, event_date, conversation_id, message_id,
            # topic, subtopic, vocabulary_id, mistake_id, context
            event_type = row[1]
            event_date = row[2]
            event_message_id = row[4]
            event_topic = str(row[5] or "").strip().casefold()
            subtopic = str(row[6] or "").strip()

            if event_message_id == current_message_id:
                continue
            if event_topic != topic_key:
                continue
            if event_type not in {
                "topic_started",
                "topic_revisited",
                "subtopic_encountered",
            }:
                continue

            label = subtopic or topic
            key = (event_type, label.casefold())
            if key in seen:
                continue
            seen.add(key)

            date_label = str(event_date or "")[:10]
            selected.append((event_type, label, date_label))
            if len(selected) >= limit:
                break

        if not selected:
            return ""

        lines = [
            "RELEVANT HISTORICAL LEARNING CONTEXT:",
            f"The learner has studied {topic} before. Use this history only when relevant.",
        ]
        for event_type, label, date_label in selected:
            suffix = f" ({date_label})" if date_label else ""
            lines.append(f"- {event_type}: {label}{suffix}")

        lines.append(
            "Do not assume mastery from prior exposure; build on earlier learning naturally."
        )
        return "\n".join(lines)

    except Exception as error:
        print(f"[WARNING] Historical topic retrieval failed: {error}")
        return ""


def build_semantic_vocabulary_context(
    text,
    topic=None,
    subtopics=None,
    limit=5,
):
    """
    Retrieve vocabulary using the main topic, subtopics,
    and semantic similarity.
    """

    if not text or not text.strip():
        return ""

    try:
        normalized_topic = normalize_topic(topic) if topic else None

        results = hybrid_retrieve_vocabulary(
            query=text,
            topic=normalized_topic,
            subtopics=subtopics or [],
            limit=limit,
        )

        if not results:
            return ""

        lines = [
            "RELEVANT VOCABULARY FROM THE LEARNER'S MEMORY:",
            f"Current conversation topic: {normalized_topic or 'Unknown'}",
            "These results were retrieved using semantic similarity "
            "and topic relevance.",
            "Use an expression only when it genuinely fits the answer "
            "and sounds natural.",
            "Do not force them into the answer.",
        ]

        for item in results:
            similarity = item.get("similarity", 0.0)

            lines.append(
                f"- {item['term']} "
                f"(similarity: {similarity:.3f})"
            )

            if item.get("topic"):
                lines.append(f"  Topic: {item['topic']}")

            if item.get("meaning_en"):
                lines.append(f"  Meaning: {item['meaning_en']}")

            if item.get("meaning_ar"):
                lines.append(f"  Arabic meaning: {item['meaning_ar']}")

            if item.get("example"):
                lines.append(f"  Example: {item['example']}")

            if item.get("retrieval_sources"):
                lines.append(
                    "  Retrieved through: "
                    + ", ".join(item["retrieval_sources"])
                )

        return "\n".join(lines)

    except Exception as error:
        print(
            f"[WARNING] Hybrid vocabulary retrieval failed: {error}"
        )
        return ""
