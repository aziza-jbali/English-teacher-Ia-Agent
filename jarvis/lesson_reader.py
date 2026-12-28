"""Read a lesson and ask Gemini for the words and grammar. Saves nothing to a database."""
import json
import sys
from pathlib import Path


def read_text(path):
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        import pdfplumber
        pages = []
        with pdfplumber.open(path) as pdf:
            for number, page in enumerate(pdf.pages, 1):
                # small x_tolerance stops words being glued together
                text = page.extract_text(x_tolerance=1.5) or ""
                if len(text.strip()) < 50:
                    print(f"[WARNING] Page {number} has little text (scan or picture?)")
                pages.append(f"--- PAGE {number} ---\n{text}")
        return "\n\n".join(pages)
    if suffix == ".docx":
        from docx import Document
        doc = Document(path)
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            lines += [" | ".join(c.text for c in row.cells) for row in table.rows]
        return "\n".join(lines)
    if suffix == ".txt":
        return path.read_text(encoding="utf-8-sig")
    raise ValueError("Use a PDF, DOCX or TXT file.")


PROMPT = """You are preparing review cards from an English lesson for one learner.
Choose only what the learner can reuse when speaking or writing.

Rules:
- At most 10 vocabulary items and 2 grammar points.
- Ignore headers, footers, QR codes, page numbers and exercise instructions.
- For gap-fill exercises, work out the correct option. Never save wrong options.
  Set "from_gap" to true for any term you had to choose yourself.
- Do not invent audio content that is not written in the lesson.
- "source_sentence" must be a sentence from the lesson (with your answer filled in).
- "explicit" is true only if the lesson actually teaches that grammar rule.
- item_type is one of: word, expression, phrasal verb, idiom, collocation.

Return JSON only:
{"vocabulary": [{"term": "", "item_type": "", "grammatical_class": "",
  "meaning_en": "", "meaning_ar": "", "example": "", "topic": "",
  "source_sentence": "", "from_gap": false}],
 "grammar": [{"name": "", "rule": "", "example": "", "source_sentence": "",
  "explicit": false}]}

LESSON:
"""


def extract_items(text):
    import tutor  # reuses your Gemini client and JSON parser
    response = tutor.client.chat(
        model=tutor.FAST_MODEL,
        format="json",
        messages=[{"role": "user", "content": PROMPT + text}],
    )
    data = tutor.parse_json_object(response["message"]["content"])
    if data is None:
        raise ValueError("The model did not return valid JSON. Run it again.")
    return data


if __name__ == "__main__":
    text = read_text(Path(sys.argv[1]))
    sys.stdout.reconfigure(encoding="utf-8")  # Arabic on Windows
    print(json.dumps(extract_items(text), ensure_ascii=False, indent=2))
    
