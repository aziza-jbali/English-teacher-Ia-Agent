"""Saved mistakes and spaced reviews. Python runs reviews, not the LLM."""
import re

from jarvis.llm import ask_gemini
from jarvis.memory import get_due_mistakes, get_mistakes, get_recurring_mistakes


def normalize(text):
    """Ignore case, repeated whitespace, and punctuation for comparison."""

    text = str(text or "").casefold()
    text = re.sub(r"[^\w\s']", "", text)

    return " ".join(text.split())


def wants_to_start_reviews(message):
    text = normalize(message).strip()

    patterns = [
        r"\b(start|begin|resume|continue|return to)\s+(my\s+|the\s+|our\s+)?(english\s+)?reviews?\b",

        r"\b(let us|let'?s)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

        r"\b(can we|could we|shall we)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

        r"\bi (want|would like|wanna)\s+to\s+(start|begin|do|continue|resume|return to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

        r"^(let\s+s|let'?s|let us)\s+(go\s+)?back$",
        r"^(come|get)\s+back$",
        r"^back\s+to\s+(the\s+)?review$",
        r"^(continue|resume)\s*$",
        r"\bquiz me on my mistakes\b",
        r"\bpractice my saved mistakes\b",
    ]

    return any(re.search(pattern, text) for pattern in patterns)


def wants_to_pause_reviews(message):
    text = normalize(message)

    patterns = [
        r"\b(stop|pause|disable|cancel)\s+(the\s+)?(reviews?|review session)\b",
        r"\bno more reviews?\b",
        r"\bno reviews? (for now|right now|today)\b",
        r"\bnot now\b",
        r"\bmaybe later\b",
        r"\blet's talk about something else\b",
        r"\blet us talk about something else\b",
        r"\bchange the subject\b",
        r"\bi do not want (a )?review\b",
        r"\bi don't want (a )?review\b",
        r"\bcould you stop giving me reviews?\b",
    ]

    return any(re.search(pattern, text) for pattern in patterns)


def extract_review_answer(message):
    """Extract an explicitly submitted answer to a pending review."""

    pattern = (
        r"^\s*my\s+answer\s+to\s+the\s+review\s+is"
        r"\s*[:：]\s*(.+?)\s*$"
    )

    match = re.match(
        pattern,
        str(message or ""),
        flags=re.IGNORECASE | re.DOTALL,
    )

    return match.group(1).strip() if match else None


def find_mistake_by_id(mistake_id):
    """Find a saved mistake by its database ID."""

    for row in get_mistakes():
        if row[0] == mistake_id:
            return row

    return None


def normalize_review_answer(text):
    """Normalize a review answer for punctuation-insensitive exact matching."""

    text = str(text or "").casefold().strip()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def evaluate_review_answer(user_answer, mistake):
    """Return (correct, feedback), or (None, error_message) on failure."""

    original = mistake[1]
    correction = mistake[2]
    explanation = mistake[3]
        # Accept exact saved corrections despite punctuation/capitalization differences.
    if (
        correction
        and normalize_review_answer(user_answer)
        == normalize_review_answer(correction)
    ):
        return True, "Your answer matches the saved correction."

    prompt = f"""
You are evaluating an English learner's answer in a spaced-repetition review.

Saved original sentence:
{original}

Expected correction:
{correction}

Explanation of the target rule:
{explanation}

Learner's answer:
{user_answer}

Evaluation rules:

1. Evaluate the learner's actual English, not whether it matches the expected
   correction word for word.

2. Accept a grammatically correct alternative if it preserves the original
   meaning and correctly demonstrates the target rule.

3. Do not reject an answer just because it uses different words, a different
   sentence structure, or a valid alternative expression.

4. Reject the answer only if it contains a relevant grammatical error,
   changes the intended meaning, or fails to demonstrate the target rule.

5. Do not require the learner to reproduce the exact saved correction.

6. If both the expected correction and the learner's alternative are valid
   English, accept the learner's answer.

Return exactly one JSON object:
{{"correct": true, "feedback": "Short explanation"}}

The correct value must be a JSON boolean.
"""

    last_error = "The model returned an empty or invalid response."

    for attempt in range(2):
        try:
            data = ask_gemini("Evaluate the answer now.", system=prompt)

            if data and isinstance(data.get("correct"), bool):
                feedback = data.get("feedback", "")

                if not isinstance(feedback, str):
                    feedback = ""

                return data["correct"], feedback.strip()

        except Exception as error:
            last_error = str(error)

    return None, last_error


def find_due_reviews(limit=2):
    """Return distinct due mistakes, oldest first."""

    candidates = get_due_mistakes(limit=1000)

    due_mistakes = []
    seen = set()

    for row in candidates:
        key = (
            normalize(row[1]),
            normalize(row[2]),
        )

        if not key[0] or not key[1] or key in seen:
            continue

        seen.add(key)
        due_mistakes.append(row)

        if len(due_mistakes) >= limit:
            break

    return due_mistakes


def build_mistake_memory():
    saved_mistakes = get_mistakes()

    unique_mistakes = []
    seen = set()

    for row in reversed(saved_mistakes):
        original, correction = row[1], row[2]

        key = (
            normalize(original),
            normalize(correction),
        )

        if key in seen:
            continue

        seen.add(key)
        unique_mistakes.append(row)

        if len(unique_mistakes) >= 10:
            break

    lines = [
        "STRUCTURED ENGLISH MISTAKE MEMORY:",
        "These are database records, not invented examples.",
        "When asked to list saved mistakes, use only these records.",
        "Preserve original sentences and corrections exactly.",
    ]

    for row in unique_mistakes:
        (
            _,
            original,
            correction,
            explanation,
            category,
            _,
        ) = row

        lines.extend([
            f"Original: {original}",
            f"Correction: {correction}",
            f"Explanation: {explanation}",
            f"Category: {category}",
            "",
        ])

    if not unique_mistakes:
        lines.append("No structured mistakes have been saved.")

    return "\n".join(lines)


def build_recurring_mistake_memory():
    """Prepare recurring mistakes for personalized English practice."""

    recurring = get_recurring_mistakes()

    lines = [
        "RECURRING MISTAKE ANALYSIS:",
        "Use these patterns to personalize explanations and practice.",
        "Occurrence counts are saved database records, not guaranteed separate attempts.",
    ]

    if not recurring:
        lines.append("No recurring mistakes identified yet.")

    else:
        for item in recurring[:5]:
            lines.append(
                f"Original: {item['original']} | "
                f"Correction: {item['correction']} | "
                f"Category: {item['category']} | "
                f"Saved records: {item['occurrences']}"
            )

    return "\n".join(lines)
