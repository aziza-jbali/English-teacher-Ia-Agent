"""Turn the tutor's three-part reply into cards and spoken text."""
import difflib
import html
import re

_SECTIONS = {
    "english correction": "correction",
    "correction": "correction",
    "why / more natural english": "why",
    "answer": "answer",
    "new word": "new_word",
    "vocabulary": "new_word",
}


def parse_answer(answer):
    sections = {}
    current = None

    for line in str(answer).splitlines():
        key = re.sub(r"[*#_`]", "", line).strip().rstrip(":").strip().lower()

        if key in _SECTIONS:
            current = _SECTIONS[key]
            sections.setdefault(current, [])
        elif current:
            sections[current].append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items()}


def prepare_speech_text(answer):
    answer = str(answer)

    heading_pattern = re.compile(
        r"(?im)^\s*\**\s*"
        r"(English correction|Why\s*/\s*More natural English|Answer)"
        r"\s*:?\s*\**\s*$"
    )

    matches = list(heading_pattern.finditer(answer))
    sections = {}

    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(answer)
        sections[match.group(1).lower()] = answer[start:end].strip()

    def clean_text(text):
        text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
        text = re.sub(r"\*(.*?)\*", r"\1", text)
        text = re.sub(r"`(.*?)`", r"\1", text)
        # Emoji would be read aloud by name.
        text = re.sub(r"[\u2600-\u27bf\ufe0f\u200d\U0001f000-\U0001faff]", "", text)
        return text.strip()

    correction = clean_text(sections.get("english correction", ""))
    tutor_answer = clean_text(sections.get("answer", ""))

    if not tutor_answer:
        # A heading is missing: speak everything rather than lose a part.
        return clean_text(
            re.sub(
                r"(?im)^[\s*#]*(English correction|Why\s*/\s*More natural English|Answer)"
                r"\s*\**\s*:\s*\**",
                "",
                answer,
            )
        )

    # Praise for a correct sentence is on screen; do not say it every time.
    if not correction or "already correct" in correction.lower():
        return tutor_answer

    return f"{correction}\n\n{tutor_answer}"


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"[*#_`>]", "", text or "")).strip()


def short(text, limit=170):
    text = plain(text)
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def correction_html(user_text, correction):
    esc = html.escape

    if not correction:
        return '<span class="hud-muted">Corrections will appear here.</span>'

    fixed = plain(correction)

    # Praise is not a corrected sentence, so do not compare it with the message.
    if "already correct" in fixed.lower():
        return "Nice, no corrections needed."

    if user_text and "\n" not in correction.strip() and len(fixed.split()) <= 30:
        a = user_text.split()
        b = fixed.split()

        def norm(w):
            return re.sub(r"\W+", "", w.lower())

        sm = difflib.SequenceMatcher(None, [norm(w) for w in a], [norm(w) for w in b])

        old = []
        new = []
        changed = False

        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                old += [esc(w) for w in a[i1:i2]]
                new += [esc(w) for w in b[j1:j2]]
            else:
                changed = True
                old += [f'<span class="old">{esc(w)}</span>' for w in a[i1:i2]]
                new += [f'<span class="new">{esc(w)}</span>' for w in b[j1:j2]]

        if not changed:
            return "Nice, no corrections needed."

        return f"{' '.join(old)} → {' '.join(new)}"

    return esc(short(correction, 140))


def correction_line(user_text, correction):
    """The correction as one short line, or "" when there is nothing to correct."""
    lines = [line.strip().lstrip("-•* ") for line in (correction or "").splitlines()]
    first = next((line for line in lines if line), "")

    if not first:
        return ""

    line = correction_html(user_text, first)
    return "" if line == "Nice, no corrections needed." else line


def card(label, body, extra_class=""):
    return (
        f'<div class="hud-card {extra_class}">'
        f'<div class="hud-label">{label}</div>{body}</div>'
    )
