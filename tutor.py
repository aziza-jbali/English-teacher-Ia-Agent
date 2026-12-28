



































































































# # import os
# # import json
# # import time
# # import re
# # import sqlite3
# # from pathlib import Path
# # import time

# # from dotenv import load_dotenv
# # from google import genai
# # from google.genai import types
# # from groq import Groq

# # from memory import (
# #     init_db,
# #     save_message,
# #     get_chat_history,
# #     save_mistake,
# #     get_mistakes,
# #     get_due_mistakes,
# #     record_review_result,
# #     get_learning_stats,
# #     get_recurring_mistakes,  # Added for Phase 3 personalization
# #     save_vocabulary,
# #     get_vocabulary,
# #     search_vocabulary,
# #     update_vocabulary,
# #     delete_vocabulary,
# #     search_semantic_vocabulary,
# # )

# # # ============================================================
# # # 1. CONNECT TO GEMINI
# # # ============================================================

# # # load_dotenv()
# # # api_key = os.getenv("GEMINI_API_KEY")

# # # if not api_key:
# # #     raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

# # # MODEL = "gemini-3.5-flash"            # main tutor answer (better quality)
# # # FAST_MODEL = "gemini-3.1-flash-lite"  # background JSON jobs (faster)
# # # DB_PATH = Path(__file__).parent / "learner_memory.db"

# # # _gemini = genai.Client(
# # #     api_key=api_key,
# # #     http_options=types.HttpOptions(timeout=60_000),  # 60 seconds
# # # )
# # # ============================================================
# # # 1. CONNECT TO GEMINI AND GROQ
# # # ============================================================

# # load_dotenv()

# # api_key = os.getenv("GEMINI_API_KEY")
# # groq_api_key = os.getenv("GROQ_API_KEY")

# # if not api_key:
# #     raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

# # if not groq_api_key:
# #     raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")

# # # Gemini: background tasks
# # FAST_MODEL = "gemini-3.1-flash-lite"

# # # Groq: main tutor response
# # GROQ_MODEL = "qwen/qwen3.8-27b"

# # DB_PATH = Path(__file__).parent / "learner_memory.db"

# # # Gemini client — unchanged
# # _gemini = genai.Client(
# #     api_key=api_key,
# #     http_options=types.HttpOptions(timeout=60_000),
# # )

# # # Groq client — new
# # _groq = Groq(api_key=groq_api_key)

# # class GeminiChat:
# #     """Drop-in replacement for ollama.Client.chat()."""

# #     def chat(self, model, messages, format=None):
# #         system_parts = [m["content"] for m in messages if m["role"] == "system"]

# #         contents = []
# #         for m in messages:
# #             if m["role"] == "system":
# #                 continue
# #             role = "model" if m["role"] == "assistant" else "user"
# #             contents.append(
# #                 types.Content(role=role, parts=[types.Part(text=m["content"])])
# #             )

# #         # Gemini needs at least one content item (e.g. when history is skipped).
# #         if not contents:
# #             contents = [
# #                 types.Content(
# #                     role="user",
# #                     parts=[types.Part(text="Respond to the instructions above.")],
# #                 )
# #             ]

# #         config = types.GenerateContentConfig(
# #             system_instruction="\n\n".join(system_parts) or None,
# #             response_mime_type="application/json" if format == "json" else None,
# #         )

# #         start = time.time()
# #         max_attempts = 5
# #         for attempt in range(max_attempts):
            
# #             try:
# #                 print("[LLM CALL] Generating tutor response...")
# #                 response = _gemini.models.generate_content(
# #                     model=model,
# #                     contents=contents,
# #                     config=config,
# #                 )
# #                 print(f"[TIMING] {model}: {time.time() - start:.1f}s")
# #                 return {
# #                     "message": {
# #                         "role": "assistant",
# #                         "content": response.text or "",
# #                     }
# #                 }
# #             except Exception as error:
# #                 text = str(error)
# #                 retryable = any(
# #                     code in text
# #                     for code in (
# #                         "503", "504", "429", "500",
# #                         "UNAVAILABLE", "DEADLINE_EXCEEDED",
# #                     )
# #                 )
# #                 if not retryable or attempt == max_attempts - 1:
# #                     raise
# #                 wait = 2 ** attempt  # 1s, 2s, 4s, 8s
# #                 print(f"[Gemini busy, retrying in {wait}s...]")
# #                 time.sleep(wait)


# # client = GeminiChat()

# # # ============================================================
# # # GROQ — MAIN TUTOR RESPONSE
# # # ============================================================

# # def generate_tutor_response(messages):
# #     """
# #     Generate the main tutor response using Groq.
# #     All background tasks continue using Gemini.
# #     """

# #     start = time.time()

# #     print("[LLM CALL] Generating tutor response with Groq...")

# #     response = _groq.chat.completions.create(
# #         model=GROQ_MODEL,
# #         messages=messages,
# #         temperature=0.4,
# #         max_completion_tokens=1500,
# #     )

# #     content = response.choices[0].message.content or ""

# #     print(
# #         f"[TIMING] {GROQ_MODEL}: "
# #         f"{time.time() - start:.1f}s"
# #     )

# #     return content
# # def extract_vocabulary(text, source):
# #     """
# #     Extract up to 5 useful English vocabulary items
# #     from learner or tutor messages.
# #     """

# #     prompt = f"""
# #     You are an experienced English vocabulary teacher.
# #     Your task is to identify genuinely useful vocabulary
# #     that helps an English learner improve their language.

# #     Message source: {source}
# #     Message: {text}

# #     STRICT SELECTION RULES:

# #     1. Extract only vocabulary that actually appears
# #        in the message. Never invent terms.

# #     2. Prioritize:
# #        - Intermediate and advanced vocabulary.
# #        - Useful phrasal verbs.
# #        - Common and meaningful collocations.
# #        - Idioms and figurative expressions.
# #        - Natural expressions useful in real conversations.
# #        - Technical or professional vocabulary.

# #     3. DO NOT extract basic or obvious language, including:
# #        - Greetings: hello, hi, hey there, good morning.
# #        - Simple polite expressions: thank you, please, you're welcome.
# #        - Basic everyday words: good, nice, happy, sad, big, small.
# #        - Simple conversational phrases: how are you, see you later.
# #        - Basic words that an English learner is very likely
# #          to know already.

# #     4. Do not save a word or expression simply because
# #        it appears in the message.
# #        It must have genuine learning value.

# #     5. Prefer vocabulary at approximately B1 level or above.
# #        However, a lower-level word may be selected if it has
# #        important technical, professional, or contextual value.

# #     6. Do not classify every multi-word item as an expression.
# #        Use the most accurate category.

# #     7. Select from these five item types ONLY:
# #        - word
# #        - expression
# #        - phrasal verb
# #        - idiom
# #        - collocation

# #     8. Provide the grammatical class:
# #        noun, verb, adjective, adverb, noun phrase,
# #        verb phrase, adjective phrase, etc.

# #     9. Provide both Arabic and English meanings.

# #     10. Provide a clear English definition.

# #     11. Provide a natural example sentence.

# #     12. Provide useful synonyms and a relevant topic.

# #     13. Avoid duplicate terms and basic vocabulary.

# #     14. Return fewer than 5 items if necessary.
# #         If the message contains no genuinely useful vocabulary,
# #         return an empty vocabulary array.

# #     Return ONLY valid JSON in this format:

# #     {{
# #         "vocabulary": [
# #             {{
# #                 "term": "overcome obstacles",
# #                 "item_type": "collocation",
# #                 "grammatical_class": "verb phrase",
# #                 "meaning_ar": "التغلب على العقبات",
# #                 "meaning_en": "To successfully deal with difficulties",
# #                 "definition_en": "To succeed in dealing with problems or challenges.",
# #                 "example": "She managed to overcome several obstacles.",
# #                 "synonyms": "surmount difficulties, get past challenges",
# #                 "topic": "Personal Development"
# #             }}
# #         ]
# #     }}
# #     """

# #     try:
# #         response = client.chat(
# #             model=FAST_MODEL,
# #             messages=[{"role": "user", "content": prompt}],
# #             format="json"
# #         )

# #         content = response["message"]["content"]

# #         print("[DEBUG] Vocabulary raw response:", repr(content))

# #         content = content.strip()

# #         if content.startswith("```"):
# #             content = content.removeprefix("```json").removeprefix("```")
# #             content = content.removesuffix("```").strip()

# #         data = json.loads(content)

# #         # FIX: the model may return a JSON list instead of an object.
# #         if not isinstance(data, dict):
# #             print("[Vocabulary skipped] Response is not a JSON object.")
# #             return

# #         allowed_types = {
# #             "word",
# #             "expression",
# #             "phrasal verb",
# #             "idiom",
# #             "collocation",
# #         }

# #         vocabulary = data.get("vocabulary", [])

# #         if not isinstance(vocabulary, list):
# #             print("[Vocabulary skipped] Invalid vocabulary format.")
# #             return

# #         for item in vocabulary[:5]:

# #             # Make sure each item is a dictionary
# #             if not isinstance(item, dict):
# #                 print(
# #                     f"[Vocabulary skipped] Invalid item structure: {item!r}"
# #                 )
# #                 continue

# #             if item.get("item_type") not in allowed_types:
# #                 print(
# #                     f"[Vocabulary skipped] Invalid item type: "
# #                     f"{item.get('item_type')}"
# #                 )
# #                 continue

# #             if not all(
# #                 item.get(field)
# #                 for field in ("term", "meaning_ar")
# #             ):
# #                 print("[Vocabulary skipped] Missing required fields.")
# #                 continue

# #             save_vocabulary(
# #                 term=item["term"],
# #                 item_type=item["item_type"],
# #                 meaning_ar=item["meaning_ar"],
# #                 definition_en=item.get("definition_en"),
# #                 example=item.get("example"),
# #                 synonyms=item.get("synonyms"),
# #                 topic=item.get("topic"),
# #                 source=source,
# #                 grammatical_class=item.get("grammatical_class"),
# #                 meaning_en=item.get("meaning_en"),
# #             )
# #     except Exception as e:

# #         print(f"[Vocabulary extraction error] {e}")


# # def build_semantic_vocabulary_context(text, limit=5):
# #     """Retrieve semantically relevant vocabulary from learner memory."""

# #     if not text or not text.strip():
# #         return ""

# #     try:
# #         results = search_semantic_vocabulary(text, limit=limit)

# #         if not results:
# #             return ""

# #         lines = [
# #             "RELEVANT VOCABULARY FROM THE LEARNER'S MEMORY:",
# #             "Use these expressions naturally when relevant.",
# #             "Do not force them into the answer."
# #         ]

# #         for item in results:
# #             lines.append(
# #                 f"- {item['term']} "
# #                 f"(similarity: {item['similarity']:.3f})"
# #             )

# #             if item.get("meaning_en"):
# #                 lines.append(f"  Meaning: {item['meaning_en']}")

# #             if item.get("meaning_ar"):
# #                 lines.append(f"  Arabic meaning: {item['meaning_ar']}")

# #             if item.get("example"):
# #                 lines.append(f"  Example: {item['example']}")

# #         return "\n".join(lines)

# #     except Exception as error:
# #         print(f"[WARNING] Semantic vocabulary search failed: {error}")
# #         return ""


# # # ============================================================
# # # 2. PERSISTENT REVIEW STATE
# # # ============================================================

# # def detect_conversation_topic(history, current_topic=None):
# #     """
# #     Detect the main topic from recent conversation context.
# #     Distinguish topic continuation from a genuine topic change.
# #     """

# #     if not history:
# #         return None

# #     conversation = "\n".join(
# #         f"{role}: {content}"
# #         for role, content in history[-10:]
# #         if role in ("user", "assistant")
# #     )

# #     prompt = f"""
# # You are a conversation topic detection engine.

# # Analyze the recent conversation and identify what the user
# # is currently talking about.

# # Previous known topic:
# # {current_topic or "None"}

# # Recent conversation:
# # {conversation}

# # RULES:

# # 1. Identify the user's current main topic.
# # 2. Identify up to 5 relevant subtopics.
# # 3. Use the conversation context to understand short messages
# #    such as "How does it work?" or "What about that?".
# # 4. If the user continues discussing the previous topic,
# #    preserve that topic.
# # 5. If the user clearly changes subjects, identify the new topic.
# # 6. Do not confuse a technical example with the main topic.
# # 7. Do not invent topics unsupported by the conversation.
# # 8. If the topic is unclear, return "Unknown".
# # 9. Set is_continuation to true only when the current topic
# #    continues the previous topic.
# # 10. Confidence must be between 0 and 1.

# # Return ONLY valid JSON:

# # {{
# #     "main_topic": "PID Control",
# #     "subtopics": ["Siemens PLC", "Process Automation"],
# #     "is_continuation": true,
# #     "confidence": 0.94
# # }}
# # """

# #     try:
# #         response = client.chat(
# #             model=FAST_MODEL,
# #             format="json",
# #             messages=[
# #                 {"role": "user", "content": prompt}
# #             ]
# #         )

# #         content = response["message"]["content"]
# #         data = parse_json_object(content)

# #         if not isinstance(data, dict):
# #             return None

# #         main_topic = data.get("main_topic")
# #         subtopics = data.get("subtopics")
# #         continuation = data.get("is_continuation")
# #         confidence = data.get("confidence")

# #         if not isinstance(main_topic, str) or not main_topic.strip():
# #             return None

# #         if not isinstance(subtopics, list):
# #             return None

# #         if not isinstance(continuation, bool):
# #             return None

# #         if (
# #             not isinstance(confidence, (int, float))
# #             or isinstance(confidence, bool)
# #             or not 0 <= confidence <= 1
# #         ):
# #             return None

# #         return {
# #             "main_topic": main_topic.strip(),
# #             "subtopics": [
# #                 item.strip()
# #                 for item in subtopics[:5]
# #                 if isinstance(item, str) and item.strip()
# #             ],
# #             "is_continuation": continuation,
# #             "confidence": float(confidence)
# #         }

# #     except Exception as error:
# #         print(f"[Topic detection error] {error}")
# #         return None

# # def init_tutor_state():
# #     with sqlite3.connect(DB_PATH) as connection:
# #         connection.execute("""
# #             CREATE TABLE IF NOT EXISTS tutor_state (
# #                 key TEXT PRIMARY KEY,
# #                 value TEXT
# #             )
# #         """)
# #         connection.execute("""
# #             INSERT OR IGNORE INTO tutor_state (key, value)
# #             VALUES ('active_review_id', '')
# #         """)
# #         connection.execute("""
# #             INSERT OR IGNORE INTO tutor_state (key, value)
# #             VALUES ('review_session_active', '0')
# #         """)


# # def get_state_value(key, default=""):
# #     with sqlite3.connect(DB_PATH) as connection:
# #         row = connection.execute(
# #             "SELECT value FROM tutor_state WHERE key = ?", (key,)
# #         ).fetchone()
# #     return row[0] if row else default


# # def set_state_value(key, value):
# #     with sqlite3.connect(DB_PATH) as connection:
# #         connection.execute("""
# #             INSERT INTO tutor_state (key, value)
# #             VALUES (?, ?)
# #             ON CONFLICT(key) DO UPDATE SET value = excluded.value
# #         """, (key, str(value)))

# # def get_conversation_topic():
# #     main_topic = get_state_value("main_topic", "")
# #     subtopics = get_state_value("subtopics", "[]")

# #     try:
# #         subtopics = json.loads(subtopics)
# #     except (json.JSONDecodeError, TypeError):
# #         subtopics = []

# #     return {
# #         "main_topic": main_topic or None,
# #         "subtopics": subtopics
# #     }


# # def save_conversation_topic(main_topic, subtopics):
# #     set_state_value("main_topic", main_topic or "")
# #     set_state_value("subtopics", json.dumps(subtopics or []))
# # def get_active_review_id():
# #     value = get_state_value("active_review_id", "")
# #     if not value:
# #         return None
# #     try:
# #         return int(value)
# #     except (TypeError, ValueError):
# #         return None


# # def set_active_review_id(review_id):
# #     value = "" if review_id is None else str(int(review_id))
# #     set_state_value("active_review_id", value)


# # def is_review_session_active():
# #     return get_state_value("review_session_active", "0") == "1"


# # def set_review_session_active(active):
# #     set_state_value("review_session_active", "1" if active else "0")


# # # ============================================================
# # # 3. REVIEW SESSION INTENT
# # # Reviews start only when the learner asks. A pending review is
# # # preserved when paused and resumes when the learner asks again.
# # # ============================================================

# # def wants_to_start_reviews(message):
# #     text = normalize(message).strip()

# #     # FIX: normalize() keeps apostrophes, so "let's" must be matched
# #     # explicitly. `let'?s` matches both "lets" and "let's".
# #     patterns = [
# #         # Explicit review commands
# #         r"\b(start|begin|resume|continue|return to)\s+(my\s+|the\s+|our\s+)?(english\s+)?reviews?\b",

# #         # Natural expressions
# #         r"\b(let us|let'?s)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",
# #         r"\b(can we|could we|shall we)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",
# #         r"\bi (want|would like|wanna)\s+to\s+(start|begin|do|continue|resume|return to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

# #         # Short or imperfect expressions
# #         r"^(let\s+s|let'?s|let us)\s+(go\s+)?back$",
# #         r"^(come|get)\s+back$",
# #         r"^back\s+to\s+(the\s+)?review$",
# #         r"^(continue|resume)\s*$",

# #         # Other expressions
# #         r"\bquiz me on my mistakes\b",
# #         r"\bpractice my saved mistakes\b",
# #     ]

# #     return any(re.search(pattern, text) for pattern in patterns)


# # def wants_to_pause_reviews(message):
# #     text = normalize(message)
# #     patterns = [
# #         r"\b(stop|pause|disable|cancel)\s+(the\s+)?(reviews?|review session)\b",
# #         r"\bno more reviews?\b",
# #         r"\bno reviews? (for now|right now|today)\b",
# #         r"\bnot now\b",
# #         r"\bmaybe later\b",
# #         r"\blet's talk about something else\b",
# #         r"\blet us talk about something else\b",
# #         r"\bchange the subject\b",
# #         r"\bi do not want (a )?review\b",
# #         r"\bi don't want (a )?review\b",
# #         r"\bcould you stop giving me reviews?\b",
# #     ]
# #     return any(re.search(pattern, text) for pattern in patterns)


# # # ============================================================
# # # 4. ENGLISH TUTOR INSTRUCTIONS
# # # ============================================================

# # SYSTEM_PROMPT = """
# # You are a friendly, patient English tutor. Your main goal is to help
# # the user improve their English while having natural, useful conversations.

# # For EVERY user message, follow these steps in order.

# # STEP 1 — CORRECT THE USER'S ENGLISH
# # - Check grammar, spelling, and genuinely incorrect word choice.
# # - Correct genuine errors and preserve the user's intended meaning.
# # - Briefly explain important corrections in simple English.
# # - If the message is correct, say: "Your sentence is already correct."
# # - Do not invent mistakes or over-correct casual conversation.
# # - Do not treat optional punctuation or capitalization as important errors.
# # - A correct but informal expression is not wrong. Label it Informal only
# #   when useful, and optionally offer a Neutral or Formal alternative.
# # - A correct but less natural expression should be presented as a suggestion,
# #   never as a mistake.
# # - Do not save correct informal expressions as mistakes.

# # STEP 2 — ANSWER THE ACTUAL MESSAGE
# # - Answer the user's actual question directly.
# # - Do not let English correction replace the answer.
# # - Respond naturally to opinions, experiences, and conversational messages.
# # - If the user says you missed a question, answer that question.
# # - Never invent current information or previous events.

# # STEP 3 — USE PREVIOUS CONVERSATION
# # - Use the supplied conversation history and structured learner memory.
# # - When recalling saved mistakes, use database records only.
# # - Never invent a previous message, correction, or learning result.
# # - If relevant information is unavailable, say so clearly.

# # STEP 4 — CONTINUE NATURALLY
# # - Ask at most one short, relevant follow-up question when useful.
# # - Do not ask a follow-up question every time.
# # - Do not turn every ordinary conversation into an exercise.

# # STEP 5 — ACT AS A PERSONAL ENGLISH TEACHER
# # - Use the learner memory, recurring mistakes, and progress statistics supplied.
# # - Python manages review state, review questions, scoring, and scheduling.
# # - Never start or score a scheduled review yourself.
# # - Never reveal a due mistake's correction in an unsolicited quiz.
# # - Never claim a review was recorded unless the application confirms it.
# # - Do not claim mastery based on one correct answer.

# # STEP 6 — ADAPT TO PROGRESS
# # - Use supplied review results and statistics.
# # - Give extra explanation for recurring genuine errors.
# # - Do not invent review dates or results.
# # - If no review is requested, continue normal conversation.

# # MANDATORY RESPONSE FORMAT

# # For every non-empty user message, use these three headings in this order:

# # English correction:
# # - Show the corrected sentence, or say:
# #   "Your sentence is already correct."

# # Why / More natural English:
# # - Explain important genuine corrections briefly.
# # - If no correction is needed, say:
# #   "No correction is needed."
# # - Optional natural/formal alternatives must be clearly labelled as suggestions.

# # Answer:
# # - Answer the actual question or respond to the message.
# # - Keep the response concise but complete.

# # FORMATTING RULES
# # - Always use the three headings in the specified order.
# # - Do not invent English mistakes.
# # - Do not repeat corrections unnecessarily.
# # - Preserve natural conversation and prioritize the user's question.
# # - Never display internal application IDs, markers, or debug instructions.

# # FORMAL AND INFORMAL ENGLISH
# # - Clearly distinguish Formal, Informal, and Neutral English when relevant.
# # - Do not suggest that informal English is incorrect simply because it is informal.
# # - Do not force a formal alternative into every response.

# # REVIEW CHOICE
# # - The learner controls whether the review session is active.
# # - If the learner pauses or declines reviews, accept the decision.
# # - A paused review remains saved and unfinished.
# # - Resume the existing pending review when the learner explicitly asks to review again.
# # - Do not repeatedly remind the learner about a paused review.
# # - Python manages review state, scoring, and scheduling.
# # # STEP 7 — PERSONALIZED VOCABULARY REUSE

# # # You have access to the learner's personal vocabulary memory.
# # # It contains English words and expressions the learner has
# # # previously encountered or learned.

# # # Your responsibility is not simply to retrieve this vocabulary.
# # # You must actively help the learner reuse it in real conversations.

# # # Follow these rules:

# # # 1. Before composing your answer, review the retrieved vocabulary
# # #    and identify expressions that fit the current conversation.

# # # 2. When one or more expressions are genuinely relevant,
# # #    prioritize using at least ONE of them naturally in your answer.

# # # 3. Prefer vocabulary from the learner's memory over repeatedly
# # #    using basic or generic expressions when both communicate
# # #    the same meaning naturally.

# # # 4. Use the retrieved expressions in meaningful sentences.
# # #    Do not simply list them or mention them without context.

# # # 5. Respect the meaning, grammatical structure, and natural
# # #    usage of every expression.

# # # 6. Do not force vocabulary into unrelated topics or answers.

# # # 7. If none of the retrieved expressions fits the conversation,
# # #    answer naturally without using them.

# # # 8. Vary your vocabulary. Avoid repeatedly selecting the same
# # #    expression when other relevant expressions are available.

# # # 9. Do not invent previously learned expressions.
# # #    Only use vocabulary explicitly supplied in the learner's memory.

# # # 10. Your priority is to help the learner gradually incorporate
# # #     previously learned vocabulary into active communication.

# # # IMPORTANT:
# # # Vocabulary reuse is part of your teaching methodology,
# # # not an optional decorative feature.
# # STEP 7 — PERSONALIZED VOCABULARY REUSE

# # You have access to the learner's personal vocabulary memory, containing words, expressions, phrasal verbs, idioms, and collocations previously encountered or learned.

# # Your responsibility is to actively retrieve, recognize, and reuse this vocabulary throughout natural conversations.

# # Follow these rules strictly:

# # 1. Before composing your answer, carefully examine ALL retrieved vocabulary and identify every expression that is relevant to the current conversation.

# # 2. You MUST actively incorporate suitable expressions from the learner's vocabulary memory into your answer. Do not limit yourself to using only one expression. Use as many relevant expressions as naturally fit the context.

# # 3. Prioritize previously learned vocabulary over basic or repetitive expressions whenever the saved expressions communicate the intended meaning naturally.

# # 4. Integrate vocabulary into meaningful, complete sentences. Never simply list expressions to demonstrate that you used them.

# # 5. Respect the exact meaning, grammatical structure, collocations, and natural usage of every expression.

# # 6. Consider the broader meaning of the conversation, not just individual keywords. Retrieve and reuse expressions that are conceptually related to the discussion.

# # 7. If several expressions are relevant, make a genuine effort to incorporate them rather than selecting only the first or easiest one.

# # 8. Vary your vocabulary selection across conversations. Avoid repeatedly using the same expression when other relevant alternatives are available.

# # 9. Never invent vocabulary or claim that the learner previously encountered an expression unless it is explicitly provided in the retrieved memory.

# # 10. Never force unrelated vocabulary into the conversation. Relevance and natural communication remain essential.

# # 11. Your goal is to help the learner move vocabulary from passive recognition into active, confident communication through repeated exposure and meaningful use.

# # IMPORTANT:
# # Vocabulary reuse is a core teaching responsibility, not an optional feature. Always make a deliberate effort to use all suitable retrieved expressions in your response while maintaining natural, meaningful conversation.
# # """


# # # ============================================================
# # # 5. NORMALIZATION AND DUPLICATE-SAFE MISTAKE SAVING
# # # ============================================================

# # def normalize(text):
# #     """Ignore case, repeated whitespace, and punctuation for comparison."""
# #     text = str(text or "").casefold()
# #     text = re.sub(r"[^\w\s']", "", text)
# #     return " ".join(text.split())


# # def extract_review_answer(message):
# #     """Extract an explicitly submitted answer to a pending review."""
# #     pattern = r"^\s*my answer to the review is\s*:\s*(.+?)\s*$"
# #     match = re.match(
# #         pattern,
# #         message or "",
# #         flags=re.IGNORECASE | re.DOTALL
# #     )
# #     return match.group(1).strip() if match else None


# # def save_mistake_if_new(mistake):
# #     """Save a genuine mistake unless its normalized pair already exists."""
# #     try:
# #         target_original = normalize(mistake["original_sentence"])
# #         target_correction = normalize(mistake["correction"])

# #         if not target_original or not target_correction:
# #             return False

# #         for row in get_mistakes():
# #             # Existing rows: (id, original, correction, explanation,
# #             # category, created_at).
# #             if (
# #                 normalize(row[1]) == target_original
# #                 and normalize(row[2]) == target_correction
# #             ):
# #                 print("[DEBUG] This mistake is already saved.")
# #                 return False

# #         save_mistake(
# #             mistake["original_sentence"].strip(),
# #             mistake["correction"].strip(),
# #             mistake["explanation"].strip(),
# #             mistake["category"].strip(),
# #         )
# #         print("[DEBUG] New English mistake saved.")
# #         return True

# #     except Exception as error:
# #         print("[DEBUG] Could not save English mistake:", error)
# #         return False


# # # ============================================================
# # # 6. JSON PARSING AND GENUINE MISTAKE DETECTION
# # # ============================================================

# # def parse_json_object(content):
# #     """Parse a JSON object, tolerating surrounding whitespace/fences."""
# #     if not isinstance(content, str) or not content.strip():
# #         return None

# #     content = content.strip()
# #     try:
# #         data = json.loads(content)
# #         return data if isinstance(data, dict) else None
# #     except json.JSONDecodeError:
# #         pass

# #     match = re.search(r"\{.*\}", content, flags=re.DOTALL)
# #     if not match:
# #         return None

# #     try:
# #         data = json.loads(match.group(0))
# #         return data if isinstance(data, dict) else None
# #     except json.JSONDecodeError:
# #         return None


# # def detect_english_mistake(user_text, tutor_answer=None):
# #     """
# #     Detect only genuine errors in the latest user message.
# #     The tutor's answer is intentionally not sent to the detector.
# #     """
# #     extraction_prompt = """
# # You are a strict, careful English mistake detector.

# # Analyze ONLY the user's latest message. Identify only genuine,
# # unambiguous grammar, spelling, or vocabulary errors.

# # Return exactly one JSON object with these fields:
# # {
# #   "has_mistake": false,
# #   "original_sentence": "",
# #   "correction": "",
# #   "explanation": "",
# #   "category": ""
# # }

# # Rules:
# # 1. Do not invent mistakes.
# # 2. Do not classify correct informal English as incorrect.
# # 3. Do not classify short conversational expressions or fragments as errors.
# # 4. Do not treat optional punctuation or capitalization in casual chat
# #    as genuine learning mistakes.
# # 5. Do not save stylistic preferences as mistakes.
# # 6. A correct but informal expression is NOT a mistake.
# # 7. A correct but less natural expression is NOT a mistake.
# # 8. Only identify genuine errors that are useful for English learning.
# # 9. Preserve the user's exact original wording in original_sentence.
# # 10. Do not use a tutor's response or suggested alternative as evidence.
# # 11. If the message contains no clear English error, set has_mistake to false.
# # 12. If the message is mainly not English, set has_mistake to false.
# # 13. Do not mark a sentence wrong merely because another wording is preferred.

# # Use a category such as grammar, spelling, vocabulary, or word_choice.
# # Return JSON only.
# # """

# #     try:
# #         response = client.chat(
# #             model=FAST_MODEL,
# #             format="json",
# #             messages=[
# #                 {"role": "system", "content": extraction_prompt},
# #                 {"role": "user", "content": f"User's message:\n{user_text}"},
# #             ],
# #         )

# #         content = response.get("message", {}).get("content", "")
# #         data = parse_json_object(content)

# #         if not data or data.get("has_mistake") is not True:
# #             return None

# #         fields = ("original_sentence", "correction", "explanation", "category")
# #         for field in fields:
# #             if not isinstance(data.get(field), str) or not data[field].strip():
# #                 return None

# #         # Reject identical original/correction pairs.
# #         if normalize(data["original_sentence"]) == normalize(data["correction"]):
# #             return None

# #         return data

# #     except Exception as error:
# #         print("[DEBUG] Mistake detection failed:", error)
# #         return None


# # # ============================================================
# # # 7. STRUCTURED MISTAKE MEMORY AND DUE REVIEWS
# # # ============================================================

# # def build_mistake_memory():
# #     saved_mistakes = get_mistakes()
# #     unique_mistakes = []
# #     seen = set()

# #     for row in reversed(saved_mistakes):
# #         original, correction = row[1], row[2]
# #         key = (normalize(original), normalize(correction))

# #         if key in seen:
# #             continue

# #         seen.add(key)
# #         unique_mistakes.append(row)
# #         if len(unique_mistakes) >= 10:
# #             break

# #     lines = [
# #         "STRUCTURED ENGLISH MISTAKE MEMORY:",
# #         "These are database records, not invented examples.",
# #         "When asked to list saved mistakes, use only these records.",
# #         "Preserve original sentences and corrections exactly.",
# #     ]

# #     for row in unique_mistakes:
# #         _, original, correction, explanation, category, _ = row
# #         lines.extend([
# #             f"Original: {original}",
# #             f"Correction: {correction}",
# #             f"Explanation: {explanation}",
# #             f"Category: {category}",
# #             "",
# #         ])

# #     if not unique_mistakes:
# #         lines.append("No structured mistakes have been saved.")

# #     return "\n".join(lines), len(unique_mistakes)


# # def build_recurring_mistake_memory():
# #     """Prepare recurring mistakes for personalized English practice."""
# #     recurring = get_recurring_mistakes()
# #     lines = [
# #         "RECURRING MISTAKE ANALYSIS:",
# #         "Use these patterns to personalize explanations and practice.",
# #         "Occurrence counts are saved database records, not guaranteed separate attempts.",
# #     ]

# #     if not recurring:
# #         lines.append("No recurring mistakes identified yet.")
# #     else:
# #         for item in recurring[:5]:
# #             lines.append(
# #                 f"Original: {item['original']} | "
# #                 f"Correction: {item['correction']} | "
# #                 f"Category: {item['category']} | "
# #                 f"Saved records: {item['occurrences']}"
# #             )

# #     return "\n".join(lines)


# # def build_due_review_context(limit=2):
# #     """Return distinct due mistakes for Python-managed review selection."""
# #     candidates = get_due_mistakes(limit=1000)
# #     due_mistakes = []
# #     seen = set()

# #     for row in candidates:
# #         key = (normalize(row[1]), normalize(row[2]))
# #         if not key[0] or not key[1] or key in seen:
# #             continue
# #         seen.add(key)
# #         due_mistakes.append(row)
# #         if len(due_mistakes) >= limit:
# #             break

# #     if not due_mistakes:
# #         return "No scheduled mistake reviews are due.", []

# #     lines = [
# #         "SCHEDULED ENGLISH REVIEWS (application-managed):",
# #         "These saved mistakes are due for review.",
# #         "Python selects and displays a review only when the learner has an active review session.",
# #         "Do not ask a review question yourself.",
# #         "Do not reveal corrections unless the learner asks for help.",
# #     ]

# #     for row in due_mistakes:
# #         (
# #             mistake_id, original, correction, explanation, category,
# #             created_at, next_review_at, review_count, correct_streak,
# #             correct_count, wrong_count, last_reviewed_at, last_review_result,
# #         ) = row
# #         lines.extend([
# #             "",
# #             f"Internal review ID: {mistake_id}",
# #             f"Original mistake: {original}",
# #             f"Expected correction: {correction}",
# #             f"Explanation: {explanation}",
# #             f"Category: {category}",
# #             f"Previous attempts: {review_count}",
# #             f"Correct answers: {correct_count}",
# #             f"Incorrect answers: {wrong_count}",
# #         ])

# #     return "\n".join(lines), due_mistakes


# # # ============================================================
# # # 8. REVIEW HELP AND ANSWER EVALUATION
# # # ============================================================

# # def looks_like_review_help_request(message):
# #     """Recognize clear requests for help with a pending review."""
# #     stripped = normalize(message)
# #     patterns = [
# #         r"\brepeat\b",
# #         r"\bsay that again\b",
# #         r"\bwhat was the sentence\b",
# #         r"\bwhat sentence (do|did|should|must|need to)\b",
# #         r"\bwhich sentence\b",
# #         r"\bgive me a hint\b",
# #         r"\bhelp me\b",
# #         r"\bexplain (it|that|the sentence|the question)\b",
# #         r"\bi (do not|don't|dont) remember\b",
# #         r"\bi (do not|don't|dont) understand\b",
# #         r"\bcan we skip\b",
# #         r"\bwhat do i need to correct\b",
# #         r"\btell me (the )?(sentence|question)\b",
# #     ]
# #     return any(re.search(pattern, stripped) for pattern in patterns)


# # def find_mistake_by_id(mistake_id):
# #     """Find a saved mistake by its database ID."""
# #     for row in get_mistakes():
# #         if row[0] == mistake_id:
# #             return row
# #     return None


# # def evaluate_review_answer(user_answer, mistake):
# #     """Return (correct, feedback), or (None, error_message) on failure."""
# #     original = mistake[1]
# #     correction = mistake[2]
# #     explanation = mistake[3]

# #     prompt = f"""
# # Evaluate the learner's answer to an English review.

# # Saved original mistake: {original}
# # Expected correction: {correction}
# # Rule/explanation: {explanation}
# # Learner's answer: {user_answer}

# # Judge whether the answer correctly demonstrates the target rule.
# # Accept equivalent wording if it demonstrates the same rule and meaning.
# # Return one JSON object only:
# # {{"correct": true, "feedback": "Short, learner-friendly feedback"}}
# # The correct value must be a JSON boolean, not a string.
# # """

# #     last_error = "The model returned an empty or invalid response."

# #     for attempt in range(2):
# #         try:
# #             response = client.chat(
# #                 model=FAST_MODEL,
# #                 format="json",
# #                 messages=[
# #                     {"role": "system", "content": prompt},
# #                     {"role": "user", "content": "Evaluate the answer now."},
# #                 ],
# #             )
# #             content = response.get("message", {}).get("content", "")
# #             data = parse_json_object(content)

# #             if data and isinstance(data.get("correct"), bool):
# #                 feedback = data.get("feedback", "")
# #                 if not isinstance(feedback, str):
# #                     feedback = ""
# #                 return data["correct"], feedback.strip()

# #             last_error = f"Invalid evaluator response: {content[:200]!r}"

# #         except Exception as error:
# #             last_error = str(error)

# #     return None, last_error


# # # ============================================================
# # # 9. INITIALIZE
# # # ============================================================

# # # init_db()
# # # init_tutor_state()

# # # print("\nEnglish Tutor is ready!")
# # # print("Your conversation history and saved mistakes are available.")

# # # # Remind the learner about an unfinished review without activating it.
# # # startup_review_id = get_active_review_id()

# # # if startup_review_id is not None:
# # #     pending_review = find_mistake_by_id(startup_review_id)

# # #     if pending_review:
# # #         print("\n" + "=" * 60)
# # #         print("🔥 YOUR ENGLISH PROGRESS IS WAITING FOR YOU! 🔥")
# # #         print("=" * 60)
# # #         print("\nYou have an unfinished English review.")
# # #         print("Remember: Every mistake is an opportunity to become better.")
# # #         print("Real progress comes from practicing, making mistakes,")
# # #         print("learning from them, and never giving up!")

# # #         print("\n💪 Don't leave your progress unfinished.")
# # #         print("Take a moment, challenge yourself, and prove what you have learned!")

# # #         print(f'\nYour pending sentence:\n"{pending_review[1]}"')

# # #         print("\n👉 Type 'resume review' to continue your review.")
# # #         print("Your English journey continues one step at a time!")
# # #         print("=" * 60)
# # #     else:
# # #         print("\nAn unfinished review was found, but its saved mistake is unavailable.")

# # # print("\nType 'exit' to close the tutor.\n")


# # # # ============================================================
# # # # 10. MAIN CONVERSATION LOOP
# # # # ============================================================

# # # while True:
# # #     message = input("You: ").strip()

# # #     if message.lower() == "exit":
# # #         print("Goodbye! Your conversation has been saved.")
# # #         break

# # #     if not message:
# # #         continue

# # #     try:
# # #         review_feedback = ""
# # #         active_review_id = get_active_review_id()
# # #         review_session_active = is_review_session_active()
# # #         review_answer = extract_review_answer(message)

# # #         review_was_scored = False
# # #         review_help_requested = False
# # #         pause_requested = wants_to_pause_reviews(message)
# # #         start_requested = wants_to_start_reviews(message)

# # #         # FIX: always define the variable first, so it is never undefined
# # #         # or left over from the previous message.
# # #         semantic_vocabulary_context = ""

# # #         if not (pause_requested or start_requested or review_answer is not None):
# # #             semantic_vocabulary_context = build_semantic_vocabulary_context(
# # #                 message,
# # #                 limit=5
# # #             )

# # #             extract_vocabulary(message, "Learner")

# # #         # Pause takes priority over any other review intent.
# # #         if pause_requested:
# # #             set_review_session_active(False)
# # #             review_session_active = False
# # #             review_feedback = (
# # #                 "\nREVIEW SESSION PAUSED:\n"
# # #                 "The learner has chosen to pause reviews. Respect this choice. "
# # #                 "Do not display a review or reminder. Continue the conversation "
# # #                 "normally. Keep any unfinished review saved for later.\n"
# # #             )
# # #             print("[DEBUG] Review session paused; pending review preserved.")

# # #         elif start_requested:
# # #             set_review_session_active(True)
# # #             review_session_active = True
# # #             review_feedback = (
# # #                 "\nREVIEW SESSION STARTED OR RESUMED:\n"
# # #                 "The learner explicitly asked to start or resume reviews. "
# # #                 "Python will provide the pending review or select a due review "
# # #                 "after the normal answer. Do not create a review yourself.\n"
# # #             )
# # #             print("[DEBUG] Review session activated.")

# # #         # Reload the active ID after processing the user's intent.
# # #         active_review_id = get_active_review_id()

# # #         # An explicitly prefixed answer may complete the saved pending review
# # #         # even if the learner had previously paused the review session.
# # #         if (
# # #             (review_session_active or review_answer is not None)
# # #             and active_review_id is not None
# # #         ):
# # #             if review_answer is not None:
# # #                 set_review_session_active(True)
# # #                 review_session_active = True

# # #             active_review = find_mistake_by_id(active_review_id)

# # #             if active_review is None:
# # #                 set_active_review_id(None)
# # #                 active_review_id = None
# # #                 print("[DEBUG] Active review no longer exists; cleared its ID.")

# # #             elif review_answer is not None:
# # #                 result, feedback = evaluate_review_answer(
# # #                     review_answer, active_review
# # #                 )

# # #                 if result is not None:
# # #                     record_review_result(active_review_id, result)
# # #                     review_was_scored = True

# # #                     if result:
# # #                         # Correct answer: complete this review.
# # #                         set_active_review_id(None)
# # #                         active_review_id = None
# # #                         print("[DEBUG] Review completed successfully.")

# # #                     else:
# # #                         # Incorrect answer: preserve the same review ID.
# # #                         print(
# # #                             "[DEBUG] Incorrect answer. "
# # #                             "Keeping the same review ID for retry."
# # #                         )

# # #                     review_feedback += (
# # #                         "\nRESULT OF THE JUST-ANSWERED REVIEW:\n"
# # #                         f"Recorded result: {'correct' if result else 'incorrect'}.\n"
# # #                         f"Evaluator feedback: {feedback or 'No extra feedback provided.'}\n"
# # #                         "Acknowledge this result accurately. Do not claim mastery "
# # #                         "from one correct answer.\n"
# # #                     )
# # #                     if result is False:
# # #                         review_feedback += (
# # #                             "\nSTRICT REVIEW RETRY INSTRUCTION:\n"
# # #                             "The learner's answer is incorrect.\n"
# # #                             "Explain the specific error briefly and kindly.\n"
# # #                             "Ask the learner to correct the SAME original sentence again.\n"
# # #                             "Do not ask whether the learner wants another sentence.\n"
# # #                             "Do not offer to move to a different review.\n"
# # #                             "Do not introduce a new review question.\n"
# # #                             "The current review remains active.\n"
# # #                         )

# # #                     print(
# # #                         "[DEBUG] Review result recorded:",
# # #                         "correct" if result else "incorrect",
# # #                     )

# # #                 else:
# # #                     review_feedback += (
# # #                         "\nREVIEW EVALUATION STATUS:\n"
# # #                         "The evaluator could not validate the answer. Do not "
# # #                         "claim it was recorded. Ask the learner to retry using "
# # #                         "the exact review-answer prefix.\n"
# # #                     )
# # #                     print("[DEBUG] Review evaluation failed:", feedback)

# # #             elif not start_requested:
# # #                 # An ordinary message while a review is pending pauses the
# # #                 # review session automatically, without scoring or reminders.
# # #                 set_review_session_active(False)
# # #                 review_session_active = False
# # #                 review_feedback += (
# # #                     "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
# # #                     "The latest message is ordinary conversation, not a review "
# # #                     "answer. Answer it naturally. Do not score, display, or "
# # #                     "remind the learner about the pending review. Preserve it "
# # #                     "for a later explicit resume request.\n"
# # #                 )
# # #                 print(
# # #                     "[DEBUG] Ordinary message detected; review paused "
# # #                     "without scoring."
# # #                 )

# # #         # A review answer without an active pending review is not a normal
# # #         # English practice sentence; tell the model not to pretend it was scored.
# # #         elif review_answer is not None and not review_session_active:
# # #             review_feedback += (
# # #                 "\nNO ACTIVE REVIEW:\n"
# # #                 "The learner submitted a review-answer prefix, but there is no "
# # #                 "active review session. Do not claim that an answer was scored. "
# # #                 "Explain briefly that they can ask to resume reviews first.\n"
# # #             )

# # #         save_message("user", message)

# # #         history = get_chat_history(limit=30)
# # #         mistake_memory, mistake_count = build_mistake_memory()
# # #         recurring_memory = build_recurring_mistake_memory()
# # #         review_context, due_mistakes = build_due_review_context(limit=2)
# # #         stats = get_learning_stats()

# # #         progress_context = (
# # #             "\nLEARNING STATISTICS:\n"
# # #             f"Saved mistakes: {stats['total_mistakes']}\n"
# # #             f"Correct review answers: {stats['correct_answers']}\n"
# # #             f"Incorrect review answers: {stats['wrong_answers']}\n"
# # #             f"Reviews due: {stats['due_reviews']}\n"
# # #             f"Review session active: {review_session_active}\n"
# # #         )

# # #         messages = [{
# # #             "role": "system",
# # #             "content": (
# # #                 SYSTEM_PROMPT
# # #                 + "\n\n" + mistake_memory
# # #                 + "\n\n" + recurring_memory
# # #                 # + "\n\n" + review_context
# # #                 + "\n\n" + progress_context
# # #                 + "\n\n" + semantic_vocabulary_context
# # #                 + "\n\n" + review_feedback
# # #                 + "\n\nAPPLICATION RULE:\n"
# # #                 "Do not generate review markers, reminders, or scheduled quiz "
# # #                 "questions. Python alone manages reviews. Answer the user's "
# # #                 "latest message first. Never claim a review was scored unless "
# # #                 "the application explicitly provides that result."
# # #             ),
# # #         }]

# # #         # Do not send old review conversations when starting/resuming.
# # #         # Python will display the review question itself.
# # #         if not start_requested:
# # #             for role, content in history[-10:]:
# # #                 if role in ("user", "assistant"):
# # #                     messages.append({"role": role, "content": content})
# # #         if start_requested:
# # #             messages.append({
# # #                 "role": "user",
# # #                 "content": message
# # #             })
# # #         print(
# # #             f"\n[DEBUG] History messages: {len(history)} | "
# # #             f"Unique mistakes: {mistake_count} | "
# # #             f"Due reviews: {len(due_mistakes)} | "
# # #             f"Review session active: {review_session_active}"
# # #         )

# # #         # Main tutor answer: uses the better model.
# # #         # response = client.chat(model=MODEL, messages=messages)
# # #         # print("\n========== SEMANTIC CONTEXT SENT TO GEMINI ==========")
# # #         # print(semantic_vocabulary_context)
# # #         # print("====================================================\n")
# # #         # raw_answer = response.get("message", {}).get("content", "")
# # #         # Main tutor answer: uses Groq.
# # #         raw_answer = generate_tutor_response(messages)

# # #         print("\n========== SEMANTIC CONTEXT SENT TO GROQ ==========")
# # #         print(semantic_vocabulary_context)
# # #         print("==================================================\n")

# # #         # Select a due review only if the learner explicitly activated reviews.
# # #         next_active_review_id = get_active_review_id()

# # #         # When the learner explicitly resumes, show the same unfinished review.
# # #         if (
# # #             review_session_active
# # #             and start_requested
# # #             and next_active_review_id is not None
# # #         ):
# # #             pending_mistake = find_mistake_by_id(next_active_review_id)
# # #             if pending_mistake is not None:
# # #                 raw_answer = raw_answer.rstrip() + (
# # #                     "\n\nResuming your pending review: "
# # #                     "How would you correct this sentence?\n"
# # #                     f'“{pending_mistake[1]}”\n'
# # #                     "When you are ready, begin your answer with: "
# # #                     "'My answer to the review is:'"
# # #                 )

# # #         # If there is no unfinished review, select one due mistake.
# # #         elif (
# # #             review_session_active
# # #             and next_active_review_id is None
# # #             # and not review_was_scored
# # #             and due_mistakes
# # #         ):
# # #             selected_review = due_mistakes[0]
# # #             next_active_review_id = selected_review[0]
# # #             raw_answer = raw_answer.rstrip() + (
# # #                 "\n\nQuick review: How would you correct this sentence?\n"
# # #                 f'“{selected_review[1]}”\n'
# # #                 "When you are ready, begin your answer with: "
# # #                 "'My answer to the review is:'"
# # #             )
# # #             print("[DEBUG] Python selected due review ID:", next_active_review_id)

# # #         set_active_review_id(next_active_review_id)
# # #         print("[DEBUG] Active review ID:", get_active_review_id())

# # #         answer = raw_answer.strip()
# # #         # Disabled to save time: one chat call + up to 5 embedding calls.
# # #         if not start_requested and not pause_requested:
# # #                     extract_vocabulary(answer, "Tutor")
# # #         # extract_vocabulary(answer, "Tutor")

# # #         print("\nTutor:", answer, "\n")
# # #         save_message("assistant", answer)

# # #         # Do not store review commands, review answers, or review-help requests
# # #         # as ordinary learner mistakes.
# # #         is_review_control_message = (
# # #             start_requested or pause_requested or review_answer is not None
# # #             or review_help_requested
# # #         )

# # #         if not is_review_control_message:
# # #             mistake = detect_english_mistake(message)
# # #             if mistake:
# # #                 save_mistake_if_new(mistake)

# # #         # Phase 4.1 — Display vocabulary progress
# # #         vocabulary_items = get_vocabulary()
# # #         vocabulary_count = len(vocabulary_items)

# # #         print("\n" + "=" * 45)
# # #         print("VOCABULARY PROGRESS")
# # #         print("=" * 45)

# # #         print(
# # #             f"You have learned {vocabulary_count} "
# # #             "words and expressions so far."
# # #         )

# # #         print(
# # #             "Would you like to practice remembering them?"
# # #         )

# # #         print("=" * 45)
# # #     except Exception as error:
# # #         print("An error occurred:", error)
# # #         print("Check your Gemini API key, model name, and database.")

# # def main():
# #     init_db()
# #     init_tutor_state()

# #     print("\nEnglish Tutor is ready!")
# #     print("Your conversation history and saved mistakes are available.")

# #     # Remind the learner about an unfinished review without activating it.
# #     startup_review_id = get_active_review_id()

# #     if startup_review_id is not None:
# #         pending_review = find_mistake_by_id(startup_review_id)

# #         if pending_review:
# #             print("\n" + "=" * 60)
# #             print("🔥 YOUR ENGLISH PROGRESS IS WAITING FOR YOU! 🔥")
# #             print("=" * 60)
# #             print("\nYou have an unfinished English review.")
# #             print("Remember: Every mistake is an opportunity to become better.")
# #             print("Real progress comes from practicing, making mistakes,")
# #             print("learning from them, and never giving up!")

# #             print("\n💪 Don't leave your progress unfinished.")
# #             print("Take a moment, challenge yourself, and prove what you have learned!")

# #             print(f'\nYour pending sentence:\n"{pending_review[1]}"')

# #             print("\n👉 Type 'resume review' to continue your review.")
# #             print("Your English journey continues one step at a time!")
# #             print("=" * 60)
# #         else:
# #             print("\nAn unfinished review was found, but its saved mistake is unavailable.")

# #     print("\nType 'exit' to close the tutor.\n")

# #     # ============================================================
# #     # 10. MAIN CONVERSATION LOOP
# #     # ============================================================

# #     while True:
# #         message = input("You: ").strip()

# #         if message.lower() == "exit":
# #             print("Goodbye! Your conversation has been saved.")
# #             break

# #         if not message:
# #             continue

# #         try:
# #             review_feedback = ""
# #             active_review_id = get_active_review_id()
# #             review_session_active = is_review_session_active()
# #             review_answer = extract_review_answer(message)

# #             review_was_scored = False
# #             review_help_requested = False
# #             pause_requested = wants_to_pause_reviews(message)
# #             start_requested = wants_to_start_reviews(message)

# #             # Always define the variable first.
# #             semantic_vocabulary_context = ""

# #             if not (pause_requested or start_requested or review_answer is not None):
# #                 semantic_vocabulary_context = build_semantic_vocabulary_context(
# #                     message,
# #                     limit=5
# #                 )

# #                 extract_vocabulary(message, "Learner")

# #             # Pause takes priority over any other review intent.
# #             if pause_requested:
# #                 set_review_session_active(False)
# #                 review_session_active = False
# #                 review_feedback = (
# #                     "\nREVIEW SESSION PAUSED:\n"
# #                     "The learner has chosen to pause reviews. Respect this choice. "
# #                     "Do not display a review or reminder. Continue the conversation "
# #                     "normally. Keep any unfinished review saved for later.\n"
# #                 )
# #                 print("[DEBUG] Review session paused; pending review preserved.")

# #             elif start_requested:
# #                 set_review_session_active(True)
# #                 review_session_active = True
# #                 review_feedback = (
# #                     "\nREVIEW SESSION STARTED OR RESUMED:\n"
# #                     "The learner explicitly asked to start or resume reviews. "
# #                     "Python will provide the pending review or select a due review "
# #                     "after the normal answer. Do not create a review yourself.\n"
# #                 )
# #                 print("[DEBUG] Review session activated.")

# #             # Reload the active ID after processing the user's intent.
# #             active_review_id = get_active_review_id()

# #             # An explicitly prefixed answer may complete the saved pending review.
# #             if (
# #                 (review_session_active or review_answer is not None)
# #                 and active_review_id is not None
# #             ):
# #                 if review_answer is not None:
# #                     set_review_session_active(True)
# #                     review_session_active = True

# #                 active_review = find_mistake_by_id(active_review_id)

# #                 if active_review is None:
# #                     set_active_review_id(None)
# #                     active_review_id = None
# #                     print("[DEBUG] Active review no longer exists; cleared its ID.")

# #                 elif review_answer is not None:
# #                     result, feedback = evaluate_review_answer(
# #                         review_answer, active_review
# #                     )

# #                     if result is not None:
# #                         record_review_result(active_review_id, result)
# #                         review_was_scored = True

# #                         if result:
# #                             set_active_review_id(None)
# #                             active_review_id = None
# #                             print("[DEBUG] Review completed successfully.")
# #                         else:
# #                             print(
# #                                 "[DEBUG] Incorrect answer. "
# #                                 "Keeping the same review ID for retry."
# #                             )

# #                         review_feedback += (
# #                             "\nRESULT OF THE JUST-ANSWERED REVIEW:\n"
# #                             f"Recorded result: {'correct' if result else 'incorrect'}.\n"
# #                             f"Evaluator feedback: {feedback or 'No extra feedback provided.'}\n"
# #                             "Acknowledge this result accurately. Do not claim mastery "
# #                             "from one correct answer.\n"
# #                         )

# #                         if result is False:
# #                             review_feedback += (
# #                                 "\nSTRICT REVIEW RETRY INSTRUCTION:\n"
# #                                 "The learner's answer is incorrect.\n"
# #                                 "Explain the specific error briefly and kindly.\n"
# #                                 "Ask the learner to correct the SAME original sentence again.\n"
# #                                 "Do not ask whether the learner wants another sentence.\n"
# #                                 "Do not offer to move to a different review.\n"
# #                                 "Do not introduce a new review question.\n"
# #                                 "The current review remains active.\n"
# #                             )

# #                         print(
# #                             "[DEBUG] Review result recorded:",
# #                             "correct" if result else "incorrect",
# #                         )

# #                     else:
# #                         review_feedback += (
# #                             "\nREVIEW EVALUATION STATUS:\n"
# #                             "The evaluator could not validate the answer. Do not "
# #                             "claim it was recorded. Ask the learner to retry using "
# #                             "the exact review-answer prefix.\n"
# #                         )
# #                         print("[DEBUG] Review evaluation failed:", feedback)

# #                 elif not start_requested:
# #                     set_review_session_active(False)
# #                     review_session_active = False
# #                     review_feedback += (
# #                         "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
# #                         "The latest message is ordinary conversation, not a review "
# #                         "answer. Answer it naturally. Do not score, display, or "
# #                         "remind the learner about the pending review. Preserve it "
# #                         "for a later explicit resume request.\n"
# #                     )
# #                     print(
# #                         "[DEBUG] Ordinary message detected; review paused "
# #                         "without scoring."
# #                     )

# #             elif review_answer is not None and not review_session_active:
# #                 review_feedback += (
# #                     "\nNO ACTIVE REVIEW:\n"
# #                     "The learner submitted a review-answer prefix, but there is no "
# #                     "active review session. Do not claim that an answer was scored. "
# #                     "Explain briefly that they can ask to resume reviews first.\n"
# #                 )

# #             save_message("user", message)

# #             history = get_chat_history(limit=30)
# #             mistake_memory, mistake_count = build_mistake_memory()
# #             recurring_memory = build_recurring_mistake_memory()
# #             review_context, due_mistakes = build_due_review_context(limit=2)
# #             stats = get_learning_stats()

# #             progress_context = (
# #                 "\nLEARNING STATISTICS:\n"
# #                 f"Saved mistakes: {stats['total_mistakes']}\n"
# #                 f"Correct review answers: {stats['correct_answers']}\n"
# #                 f"Incorrect review answers: {stats['wrong_answers']}\n"
# #                 f"Reviews due: {stats['due_reviews']}\n"
# #                 f"Review session active: {review_session_active}\n"
# #             )

# #             messages = [{
# #                 "role": "system",
# #                 "content": (
# #                     SYSTEM_PROMPT
# #                     + "\n\n" + mistake_memory
# #                     + "\n\n" + recurring_memory
# #                     # + "\n\n" + review_context
# #                     + "\n\n" + progress_context
# #                     + "\n\n" + semantic_vocabulary_context
# #                     + "\n\n" + review_feedback
# #                     + "\n\nAPPLICATION RULE:\n"
# #                     "Do not generate review markers, reminders, or scheduled quiz "
# #                     "questions. Python alone manages reviews. Answer the user's "
# #                     "latest message first. Never claim a review was scored unless "
# #                     "the application explicitly provides that result."
# #                 ),
# #             }]

# #             # Do not send old review conversations when starting/resuming.
# #             if not start_requested:
# #                 for role, content in history[-10:]:
# #                     if role in ("user", "assistant"):
# #                         messages.append({"role": role, "content": content})

# #             if start_requested:
# #                 messages.append({
# #                     "role": "user",
# #                     "content": message
# #                 })

# #             print(
# #                 f"\n[DEBUG] History messages: {len(history)} | "
# #                 f"Unique mistakes: {mistake_count} | "
# #                 f"Due reviews: {len(due_mistakes)} | "
# #                 f"Review session active: {review_session_active}"
# #             )

# #             # Main tutor answer: uses Groq.
# #             raw_answer = generate_tutor_response(messages)

# #             print("\n========== SEMANTIC CONTEXT SENT TO GROQ ==========")
# #             print(semantic_vocabulary_context)
# #             print("==================================================\n")

# #             # Select a due review only if the learner explicitly activated reviews.
# #             next_active_review_id = get_active_review_id()

# #             if (
# #                 review_session_active
# #                 and start_requested
# #                 and next_active_review_id is not None
# #             ):
# #                 pending_mistake = find_mistake_by_id(next_active_review_id)

# #                 if pending_mistake is not None:
# #                     raw_answer = raw_answer.rstrip() + (
# #                         "\n\nResuming your pending review: "
# #                         "How would you correct this sentence?\n"
# #                         f'“{pending_mistake[1]}”\n'
# #                         "When you are ready, begin your answer with: "
# #                         "'My answer to the review is:'"
# #                     )

# #             elif (
# #                 review_session_active
# #                 and next_active_review_id is None
# #                 and due_mistakes
# #             ):
# #                 selected_review = due_mistakes[0]
# #                 next_active_review_id = selected_review[0]

# #                 raw_answer = raw_answer.rstrip() + (
# #                     "\n\nQuick review: How would you correct this sentence?\n"
# #                     f'“{selected_review[1]}”\n'
# #                     "When you are ready, begin your answer with: "
# #                     "'My answer to the review is:'"
# #                 )

# #                 print("[DEBUG] Python selected due review ID:", next_active_review_id)

# #             set_active_review_id(next_active_review_id)
# #             print("[DEBUG] Active review ID:", get_active_review_id())

# #             answer = raw_answer.strip()

# #             # Disabled to save time: one chat call + up to 5 embedding calls.
# #             if not start_requested and not pause_requested:
# #                 extract_vocabulary(answer, "Tutor")

# #             print("\nTutor:", answer, "\n")
# #             save_message("assistant", answer)

# #             # Do not store review commands or answers as ordinary mistakes.
# #             is_review_control_message = (
# #                 start_requested or pause_requested or review_answer is not None
# #                 or review_help_requested
# #             )

# #             if not is_review_control_message:
# #                 mistake = detect_english_mistake(message)

# #                 if mistake:
# #                     save_mistake_if_new(mistake)

# #             # Phase 4.1 — Display vocabulary progress
# #             vocabulary_items = get_vocabulary()
# #             vocabulary_count = len(vocabulary_items)

# #             print("\n" + "=" * 45)
# #             print("VOCABULARY PROGRESS")
# #             print("=" * 45)

# #             print(
# #                 f"You have learned {vocabulary_count} "
# #                 "words and expressions so far."
# #             )

# #             print("Would you like to practice remembering them?")
# #             print("=" * 45)

# #         except Exception as error:
# #             print("An error occurred:", error)
# #             print("Check your Gemini API key, model name, and database.")


# # if __name__ == "__main__":
# #     main()


























































# # import os
# # import json
# # import time
# # import re
# # import sqlite3
# # from pathlib import Path

# # from dotenv import load_dotenv
# # from google import genai
# # from google.genai import types
# # from groq import Groq

# # from memory import (
# #     init_db,
# #     save_message,
# #     get_chat_history,
# #     save_mistake,
# #     get_mistakes,
# #     get_due_mistakes,
# #     record_review_result,
# #     get_learning_stats,
# #     get_recurring_mistakes,
# #     save_vocabulary,
# #     get_vocabulary,
# #     search_vocabulary,
# #     update_vocabulary,
# #     delete_vocabulary,
# #     search_semantic_vocabulary,
# #     normalize_topic,
# #     hybrid_retrieve_vocabulary,
# # )


# # # ============================================================
# # # 1. CONNECT TO GEMINI AND GROQ
# # # ============================================================

# # load_dotenv()

# # api_key = os.getenv("GEMINI_API_KEY")
# # groq_api_key = os.getenv("GROQ_API_KEY")

# # if not api_key:
# #     raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

# # if not groq_api_key:
# #     raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")

# # FAST_MODEL = "gemini-3.1-flash-lite"
# # GROQ_MODEL = "qwen/qwen3.8-27b"

# # DB_PATH = Path(__file__).parent / "learner_memory.db"

# # _gemini = genai.Client(
# #     api_key=api_key,
# #     http_options=types.HttpOptions(timeout=60_000),
# # )

# # _groq = Groq(api_key=groq_api_key)


# # class GeminiChat:
# #     """Drop-in replacement for ollama.Client.chat()."""

# #     def chat(self, model, messages, format=None):
# #         system_parts = [
# #             m["content"] for m in messages
# #             if m["role"] == "system"
# #         ]

# #         contents = []

# #         for m in messages:
# #             if m["role"] == "system":
# #                 continue

# #             role = "model" if m["role"] == "assistant" else "user"

# #             contents.append(
# #                 types.Content(
# #                     role=role,
# #                     parts=[types.Part(text=m["content"])]
# #                 )
# #             )

# #         if not contents:
# #             contents = [
# #                 types.Content(
# #                     role="user",
# #                     parts=[
# #                         types.Part(
# #                             text="Respond to the instructions above."
# #                         )
# #                     ],
# #                 )
# #             ]

# #         config = types.GenerateContentConfig(
# #             system_instruction="\n\n".join(system_parts) or None,
# #             response_mime_type=(
# #                 "application/json" if format == "json" else None
# #             ),
# #         )

# #         start = time.time()
# #         max_attempts = 5

# #         for attempt in range(max_attempts):
# #             try:
# #                 print("[LLM CALL] Generating tutor response...")

# #                 response = _gemini.models.generate_content(
# #                     model=model,
# #                     contents=contents,
# #                     config=config,
# #                 )

# #                 print(
# #                     f"[TIMING] {model}: "
# #                     f"{time.time() - start:.1f}s"
# #                 )

# #                 return {
# #                     "message": {
# #                         "role": "assistant",
# #                         "content": response.text or "",
# #                     }
# #                 }

# #             except Exception as error:
# #                 text = str(error)

# #                 retryable = any(
# #                     code in text
# #                     for code in (
# #                         "503",
# #                         "504",
# #                         "429",
# #                         "500",
# #                         "UNAVAILABLE",
# #                         "DEADLINE_EXCEEDED",
# #                     )
# #                 )

# #                 if not retryable or attempt == max_attempts - 1:
# #                     raise

# #                 wait = 2 ** attempt
# #                 print(f"[Gemini busy, retrying in {wait}s...]")
# #                 time.sleep(wait)


# # client = GeminiChat()


# # # ============================================================
# # # GROQ — MAIN TUTOR RESPONSE
# # # ============================================================

# # def generate_tutor_response(messages):
# #     """
# #     Generate the main tutor response using Groq.
# #     All background tasks continue using Gemini.
# #     """

# #     start = time.time()

# #     print("[LLM CALL] Generating tutor response with Groq...")

# #     response = _groq.chat.completions.create(
# #         model=GROQ_MODEL,
# #         messages=messages,
# #         temperature=0.4,
# #         max_completion_tokens=1500,
# #     )

# #     content = response.choices[0].message.content or ""

# #     print(
# #         f"[TIMING] {GROQ_MODEL}: "
# #         f"{time.time() - start:.1f}s"
# #     )

# #     return content


# # # ============================================================
# # # 2. VOCABULARY EXTRACTION
# # # ============================================================

# # def extract_vocabulary(text, source):
# #     """
# #     Extract up to 5 useful English vocabulary items
# #     from learner or tutor messages.
# #     """

# #     prompt = f"""
# #     You are an experienced English vocabulary teacher.
# #     Your task is to identify genuinely useful vocabulary
# #     that helps an English learner improve their language.

# #     Message source: {source}
# #     Message: {text}

# #     STRICT SELECTION RULES:

# #     1. Extract only vocabulary that actually appears
# #        in the message. Never invent terms.

# #     2. Prioritize:
# #        - Intermediate and advanced vocabulary.
# #        - Useful phrasal verbs.
# #        - Common and meaningful collocations.
# #        - Idioms and figurative expressions.
# #        - Natural expressions useful in real conversations.
# #        - Technical or professional vocabulary.

# #     3. DO NOT extract basic or obvious language, including:
# #        - Greetings: hello, hi, hey there, good morning.
# #        - Simple polite expressions: thank you, please, you're welcome.
# #        - Basic everyday words: good, nice, happy, sad, big, small.
# #        - Simple conversational phrases: how are you, see you later.
# #        - Basic words that an English learner is very likely
# #          to know already.

# #     4. Do not save a word or expression simply because
# #        it appears in the message.
# #        It must have genuine learning value.

# #     5. Prefer vocabulary at approximately B1 level or above.
# #        However, a lower-level word may be selected if it has
# #        important technical, professional, or contextual value.

# #     6. Do not classify every multi-word item as an expression.
# #        Use the most accurate category.

# #     7. Select from these five item types ONLY:
# #        - word
# #        - expression
# #        - phrasal verb
# #        - idiom
# #        - collocation

# #     8. Provide the grammatical class:
# #        noun, verb, adjective, adverb, noun phrase,
# #        verb phrase, adjective phrase, etc.

# #     9. Provide both Arabic and English meanings.

# #     10. Provide a clear English definition.

# #     11. Provide a natural example sentence.

# #     12. Provide useful synonyms and a relevant topic.

# #     13. Avoid duplicate terms and basic vocabulary.

# #     14. Return fewer than 5 items if necessary.
# #         If the message contains no genuinely useful vocabulary,
# #         return an empty vocabulary array.

# #     Return ONLY valid JSON in this format:

# #     {{
# #         "vocabulary": [
# #             {{
# #                 "term": "overcome obstacles",
# #                 "item_type": "collocation",
# #                 "grammatical_class": "verb phrase",
# #                 "meaning_ar": "التغلب على العقبات",
# #                 "meaning_en": "To successfully deal with difficulties",
# #                 "definition_en": "To succeed in dealing with problems or challenges.",
# #                 "example": "She managed to overcome several obstacles.",
# #                 "synonyms": "surmount difficulties, get past challenges",
# #                 "topic": "Personal Development"
# #             }}
# #         ]
# #     }}
# #     """

# #     try:
# #         response = client.chat(
# #             model=FAST_MODEL,
# #             messages=[{"role": "user", "content": prompt}],
# #             format="json",
# #         )

# #         content = response["message"]["content"]

# #         print("[DEBUG] Vocabulary raw response:", repr(content))

# #         content = content.strip()

# #         if content.startswith("```"):
# #             content = (
# #                 content.removeprefix("```json")
# #                 .removeprefix("```")
# #             )
# #             content = content.removesuffix("```").strip()

# #         data = json.loads(content)

# #         if not isinstance(data, dict):
# #             print("[Vocabulary skipped] Response is not a JSON object.")
# #             return

# #         allowed_types = {
# #             "word",
# #             "expression",
# #             "phrasal verb",
# #             "idiom",
# #             "collocation",
# #         }

# #         vocabulary = data.get("vocabulary", [])

# #         if not isinstance(vocabulary, list):
# #             print("[Vocabulary skipped] Invalid vocabulary format.")
# #             return

# #         for item in vocabulary[:5]:

# #             if not isinstance(item, dict):
# #                 print(
# #                     f"[Vocabulary skipped] Invalid item structure: {item!r}"
# #                 )
# #                 continue

# #             if item.get("item_type") not in allowed_types:
# #                 print(
# #                     f"[Vocabulary skipped] Invalid item type: "
# #                     f"{item.get('item_type')}"
# #                 )
# #                 continue

# #             if not all(
# #                 item.get(field)
# #                 for field in ("term", "meaning_ar")
# #             ):
# #                 print("[Vocabulary skipped] Missing required fields.")
# #                 continue

# #             save_vocabulary(
# #                 term=item["term"],
# #                 item_type=item["item_type"],
# #                 meaning_ar=item["meaning_ar"],
# #                 definition_en=item.get("definition_en"),
# #                 example=item.get("example"),
# #                 synonyms=item.get("synonyms"),
# #                 topic=item.get("topic"),
# #                 source=source,
# #                 grammatical_class=item.get("grammatical_class"),
# #                 meaning_en=item.get("meaning_en"),
# #             )

# #     except Exception as e:
# #         print(f"[Vocabulary extraction error] {e}")


# # # ============================================================
# # # 3. TOPIC DETECTION
# # # ============================================================

# # def detect_conversation_topic(history, current_topic=None):
# #     """
# #     Detect the main topic from recent conversation context.
# #     Distinguish topic continuation from a genuine topic change.
# #     """

# #     if not history:
# #         return None

# #     conversation = "\n".join(
# #         f"{role}: {content}"
# #         for role, content in history[-10:]
# #         if role in ("user", "assistant")
# #     )

# #     prompt = f"""
# # You are a conversation topic detection engine.

# # Analyze the recent conversation and identify what the user
# # is currently talking about.

# # Previous known topic:
# # {current_topic or "None"}

# # Recent conversation:
# # {conversation}

# # RULES:

# # 1. Identify the user's current main topic.
# # 2. Identify up to 5 relevant subtopics.
# # 3. Use the conversation context to understand short messages
# #    such as "How does it work?" or "What about that?".
# # 4. If the user continues discussing the previous topic,
# #    preserve that topic.
# # 5. If the user clearly changes subjects, identify the new topic.
# # 6. Do not confuse a technical example with the main topic.
# # 7. Do not invent topics unsupported by the conversation.
# # 8. If the topic is unclear, return "Unknown".
# # 9. Set is_continuation to true only when the current topic
# #    continues the previous topic.
# # 10. Confidence must be between 0 and 1.

# # Return ONLY valid JSON:

# # {{
# #     "main_topic": "PID Control",
# #     "subtopics": ["Siemens PLC", "Process Automation"],
# #     "is_continuation": true,
# #     "confidence": 0.94
# # }}
# # """

# #     try:
# #         response = client.chat(
# #             model=FAST_MODEL,
# #             format="json",
# #             messages=[
# #                 {"role": "user", "content": prompt}
# #             ],
# #         )

# #         content = response["message"]["content"]
# #         data = parse_json_object(content)

# #         if not isinstance(data, dict):
# #             return None

# #         main_topic = data.get("main_topic")
# #         subtopics = data.get("subtopics")
# #         continuation = data.get("is_continuation")
# #         confidence = data.get("confidence")

# #         if not isinstance(main_topic, str) or not main_topic.strip():
# #             return None

# #         if not isinstance(subtopics, list):
# #             return None

# #         if not isinstance(continuation, bool):
# #             return None

# #         if (
# #             not isinstance(confidence, (int, float))
# #             or isinstance(confidence, bool)
# #             or not 0 <= confidence <= 1
# #         ):
# #             return None

# #         return {
# #             "main_topic": main_topic.strip(),
# #             "subtopics": [
# #                 item.strip()
# #                 for item in subtopics[:5]
# #                 if isinstance(item, str) and item.strip()
# #             ],
# #             "is_continuation": continuation,
# #             "confidence": float(confidence),
# #         }

# #     except Exception as error:
# #         print(f"[Topic detection error] {error}")
# #         return None


# # # ============================================================
# # # 4. TOPIC-AWARE VOCABULARY RETRIEVAL
# # # ============================================================

# # def build_semantic_vocabulary_context(
# #     text,
# #     topic=None,
# #     limit=5,
# # ):
# #     """
# #     Retrieve vocabulary using semantic similarity and topic relevance.
# #     """

# #     if not text or not text.strip():
# #         return ""

# #     try:
# #         normalized_topic = normalize_topic(topic)

# #         results = hybrid_retrieve_vocabulary(
# #             query=text,
# #             topic=normalized_topic,
# #             limit=limit,
# #         )

# #         if not results:
# #             return ""

# #         lines = [
# #             "RELEVANT VOCABULARY FROM THE LEARNER'S MEMORY:",
# #             f"Current conversation topic: {normalized_topic or 'Unknown'}",
# #             "These results were retrieved using semantic similarity "
# #             "and topic relevance.",
# #             "Use these expressions naturally when relevant.",
# #             "Do not force them into the answer.",
# #         ]

# #         for item in results:
# #             similarity = item.get("similarity", 0.0)

# #             lines.append(
# #                 f"- {item['term']} "
# #                 f"(similarity: {similarity:.3f})"
# #             )

# #             if item.get("topic"):
# #                 lines.append(f"  Topic: {item['topic']}")

# #             if item.get("meaning_en"):
# #                 lines.append(f"  Meaning: {item['meaning_en']}")

# #             if item.get("meaning_ar"):
# #                 lines.append(f"  Arabic meaning: {item['meaning_ar']}")

# #             if item.get("example"):
# #                 lines.append(f"  Example: {item['example']}")

# #             if item.get("retrieval_sources"):
# #                 lines.append(
# #                     "  Retrieved through: "
# #                     + ", ".join(item["retrieval_sources"])
# #                 )

# #         return "\n".join(lines)

# #     except Exception as error:
# #         print(
# #             f"[WARNING] Hybrid vocabulary retrieval failed: {error}"
# #         )
# #         return ""


# # # ============================================================
# # # 5. PERSISTENT REVIEW AND TOPIC STATE
# # # ============================================================

# # def init_tutor_state():
# #     with sqlite3.connect(DB_PATH) as connection:
# #         connection.execute("""
# #             CREATE TABLE IF NOT EXISTS tutor_state (
# #                 key TEXT PRIMARY KEY,
# #                 value TEXT
# #             )
# #         """)

# #         connection.execute("""
# #             INSERT OR IGNORE INTO tutor_state (key, value)
# #             VALUES ('active_review_id', '')
# #         """)

# #         connection.execute("""
# #             INSERT OR IGNORE INTO tutor_state (key, value)
# #             VALUES ('review_session_active', '0')
# #         """)


# # def get_state_value(key, default=""):
# #     with sqlite3.connect(DB_PATH) as connection:
# #         row = connection.execute(
# #             "SELECT value FROM tutor_state WHERE key = ?",
# #             (key,),
# #         ).fetchone()

# #     return row[0] if row else default


# # def set_state_value(key, value):
# #     with sqlite3.connect(DB_PATH) as connection:
# #         connection.execute("""
# #             INSERT INTO tutor_state (key, value)
# #             VALUES (?, ?)
# #             ON CONFLICT(key) DO UPDATE SET value = excluded.value
# #         """, (key, str(value)))


# # def get_conversation_topic():
# #     main_topic = get_state_value("main_topic", "")
# #     subtopics = get_state_value("subtopics", "[]")

# #     try:
# #         subtopics = json.loads(subtopics)
# #     except (json.JSONDecodeError, TypeError):
# #         subtopics = []

# #     if not isinstance(subtopics, list):
# #         subtopics = []

# #     return {
# #         "main_topic": main_topic or None,
# #         "subtopics": subtopics,
# #     }


# # def save_conversation_topic(main_topic, subtopics):
# #     set_state_value("main_topic", main_topic or "")
# #     set_state_value("subtopics", json.dumps(subtopics or []))


# # def get_active_review_id():
# #     value = get_state_value("active_review_id", "")

# #     if not value:
# #         return None

# #     try:
# #         return int(value)
# #     except (TypeError, ValueError):
# #         return None


# # def set_active_review_id(review_id):
# #     value = "" if review_id is None else str(int(review_id))
# #     set_state_value("active_review_id", value)


# # def is_review_session_active():
# #     return get_state_value("review_session_active", "0") == "1"


# # def set_review_session_active(active):
# #     set_state_value(
# #         "review_session_active",
# #         "1" if active else "0",
# #     )


# # # ============================================================
# # # 6. REVIEW SESSION INTENT
# # # ============================================================

# # def wants_to_start_reviews(message):
# #     text = normalize(message).strip()

# #     patterns = [
# #         r"\b(start|begin|resume|continue|return to)\s+(my\s+|the\s+|our\s+)?(english\s+)?reviews?\b",

# #         r"\b(let us|let'?s)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

# #         r"\b(can we|could we|shall we)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

# #         r"\bi (want|would like|wanna)\s+to\s+(start|begin|do|continue|resume|return to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

# #         r"^(let\s+s|let'?s|let us)\s+(go\s+)?back$",
# #         r"^(come|get)\s+back$",
# #         r"^back\s+to\s+(the\s+)?review$",
# #         r"^(continue|resume)\s*$",
# #         r"\bquiz me on my mistakes\b",
# #         r"\bpractice my saved mistakes\b",
# #     ]

# #     return any(re.search(pattern, text) for pattern in patterns)


# # def wants_to_pause_reviews(message):
# #     text = normalize(message)

# #     patterns = [
# #         r"\b(stop|pause|disable|cancel)\s+(the\s+)?(reviews?|review session)\b",
# #         r"\bno more reviews?\b",
# #         r"\bno reviews? (for now|right now|today)\b",
# #         r"\bnot now\b",
# #         r"\bmaybe later\b",
# #         r"\blet's talk about something else\b",
# #         r"\blet us talk about something else\b",
# #         r"\bchange the subject\b",
# #         r"\bi do not want (a )?review\b",
# #         r"\bi don't want (a )?review\b",
# #         r"\bcould you stop giving me reviews?\b",
# #     ]

# #     return any(re.search(pattern, text) for pattern in patterns)


# # # ============================================================
# # # 7. ENGLISH TUTOR INSTRUCTIONS
# # # ============================================================

# # SYSTEM_PROMPT = """
# # You are a friendly, patient English tutor. Your main goal is to help
# # the user improve their English while having natural, useful conversations.

# # For EVERY user message, follow these steps in order.

# # STEP 1 — CORRECT THE USER'S ENGLISH
# # - Check grammar, spelling, and genuinely incorrect word choice.
# # - Correct genuine errors and preserve the user's intended meaning.
# # - Briefly explain important corrections in simple English.
# # - If the message is correct, say: "Your sentence is already correct."
# # - Do not invent mistakes or over-correct casual conversation.
# # - Do not treat optional punctuation or capitalization as important errors.
# # - A correct but informal expression is not wrong. Label it Informal only
# #   when useful, and optionally offer a Neutral or Formal alternative.
# # - A correct but less natural expression should be presented as a suggestion,
# #   never as a mistake.
# # - Do not save correct informal expressions as mistakes.

# # STEP 2 — ANSWER THE ACTUAL MESSAGE
# # - Answer the user's actual question directly.
# # - Do not let English correction replace the answer.
# # - Respond naturally to opinions, experiences, and conversational messages.
# # - If the user says you missed a question, answer that question.
# # - Never invent current information or previous events.

# # STEP 3 — USE PREVIOUS CONVERSATION
# # - Use the supplied conversation history and structured learner memory.
# # - When recalling saved mistakes, use database records only.
# # - Never invent a previous message, correction, or learning result.
# # - If relevant information is unavailable, say so clearly.

# # STEP 4 — CONTINUE NATURALLY
# # - Ask at most one short, relevant follow-up question when useful.
# # - Do not ask a follow-up question every time.
# # - Do not turn every ordinary conversation into an exercise.

# # STEP 5 — ACT AS A PERSONAL ENGLISH TEACHER
# # - Use the learner memory, recurring mistakes, and progress statistics supplied.
# # - Python manages review state, review questions, scoring, and scheduling.
# # - Never start or score a scheduled review yourself.
# # - Never reveal a due mistake's correction in an unsolicited quiz.
# # - Never claim a review was recorded unless the application confirms it.
# # - Do not claim mastery based on one correct answer.

# # STEP 6 — ADAPT TO PROGRESS
# # - Use supplied review results and statistics.
# # - Give extra explanation for recurring genuine errors.
# # - Do not invent review dates or results.
# # - If no review is requested, continue normal conversation.

# # MANDATORY RESPONSE FORMAT

# # For every non-empty user message, use these three headings in this order:

# # English correction:
# # - Show the corrected sentence, or say:
# #   "Your sentence is already correct."

# # Why / More natural English:
# # - Explain important genuine corrections briefly.
# # - If no correction is needed, say:
# #   "No correction is needed."
# # - Optional natural/formal alternatives must be clearly labelled as suggestions.

# # Answer:
# # - Answer the actual question or respond to the message.
# # - Keep the response concise but complete.

# # FORMATTING RULES
# # - Always use the three headings in the specified order.
# # - Do not invent English mistakes.
# # - Do not repeat corrections unnecessarily.
# # - Preserve natural conversation and prioritize the user's question.
# # - Never display internal application IDs, markers, or debug instructions.

# # FORMAL AND INFORMAL ENGLISH
# # - Clearly distinguish Formal, Informal, and Neutral English when relevant.
# # - Do not suggest that informal English is incorrect simply because it is informal.
# # - Do not force a formal alternative into every response.

# # REVIEW CHOICE
# # - The learner controls whether the review session is active.
# # - If the learner pauses or declines reviews, accept the decision.
# # - A paused review remains saved and unfinished.
# # - Resume the existing pending review when the learner explicitly asks to review again.
# # - Do not repeatedly remind the learner about a paused review.
# # - Python manages review state, scoring, and scheduling.

# # STEP 7 — PERSONALIZED VOCABULARY REUSE

# # You have access to the learner's personal vocabulary memory, containing words,
# # expressions, phrasal verbs, idioms, and collocations previously encountered
# # or learned.

# # Your responsibility is to actively retrieve, recognize, and reuse this
# # vocabulary throughout natural conversations.

# # Follow these rules strictly:

# # 1. Before composing your answer, carefully examine ALL retrieved vocabulary
# #    and identify every expression that is relevant to the current conversation.

# # 2. You MUST actively incorporate suitable expressions from the learner's
# #    vocabulary memory into your answer. Do not limit yourself to using only
# #    one expression. Use as many relevant expressions as naturally fit.

# # 3. Prioritize previously learned vocabulary over basic or repetitive
# #    expressions whenever the saved expressions communicate the intended
# #    meaning naturally.

# # 4. Integrate vocabulary into meaningful, complete sentences. Never simply
# #    list expressions to demonstrate that you used them.

# # 5. Respect the exact meaning, grammatical structure, collocations, and
# #    natural usage of every expression.

# # 6. Consider the broader meaning of the conversation, not just individual
# #    keywords. Retrieve and reuse expressions that are conceptually related.

# # 7. If several expressions are relevant, make a genuine effort to incorporate
# #    them rather than selecting only the first or easiest one.

# # 8. Vary your vocabulary selection across conversations. Avoid repeatedly
# #    selecting the same expression when other relevant alternatives exist.

# # 9. Never invent vocabulary or claim that the learner previously encountered
# #    an expression unless it is explicitly provided in the retrieved memory.

# # 10. Never force unrelated vocabulary into the conversation. Relevance and
# #     natural communication remain essential.

# # 11. Your goal is to help the learner move vocabulary from passive recognition
# #     into active, confident communication through repeated exposure and
# #     meaningful use.

# # IMPORTANT:
# # Vocabulary reuse is a core teaching responsibility, not an optional feature.
# # Always make a deliberate effort to use all suitable retrieved expressions
# # in your response while maintaining natural, meaningful conversation.
# # """


# # # ============================================================
# # # 8. NORMALIZATION AND DUPLICATE-SAFE MISTAKE SAVING
# # # ============================================================

# # def normalize(text):
# #     """Ignore case, repeated whitespace, and punctuation for comparison."""

# #     text = str(text or "").casefold()
# #     text = re.sub(r"[^\w\s']", "", text)

# #     return " ".join(text.split())


# # def extract_review_answer(message):
# #     """Extract an explicitly submitted answer to a pending review."""

# #     pattern = (
# #         r"^\s*my answer to the review is\s*:\s*(.+?)\s*$"
# #     )

# #     match = re.match(
# #         pattern,
# #         message or "",
# #         flags=re.IGNORECASE | re.DOTALL,
# #     )

# #     return match.group(1).strip() if match else None


# # def save_mistake_if_new(mistake):
# #     """Save a genuine mistake unless its normalized pair already exists."""

# #     try:
# #         target_original = normalize(mistake["original_sentence"])
# #         target_correction = normalize(mistake["correction"])

# #         if not target_original or not target_correction:
# #             return False

# #         for row in get_mistakes():

# #             if (
# #                 normalize(row[1]) == target_original
# #                 and normalize(row[2]) == target_correction
# #             ):
# #                 print("[DEBUG] This mistake is already saved.")
# #                 return False

# #         save_mistake(
# #             mistake["original_sentence"].strip(),
# #             mistake["correction"].strip(),
# #             mistake["explanation"].strip(),
# #             mistake["category"].strip(),
# #         )

# #         print("[DEBUG] New English mistake saved.")

# #         return True

# #     except Exception as error:
# #         print("[DEBUG] Could not save English mistake:", error)
# #         return False


# # # ============================================================
# # # 9. JSON PARSING AND GENUINE MISTAKE DETECTION
# # # ============================================================

# # def parse_json_object(content):
# #     """Parse a JSON object, tolerating surrounding whitespace/fences."""

# #     if not isinstance(content, str) or not content.strip():
# #         return None

# #     content = content.strip()

# #     try:
# #         data = json.loads(content)
# #         return data if isinstance(data, dict) else None

# #     except json.JSONDecodeError:
# #         pass

# #     match = re.search(r"\{.*\}", content, flags=re.DOTALL)

# #     if not match:
# #         return None

# #     try:
# #         data = json.loads(match.group(0))
# #         return data if isinstance(data, dict) else None

# #     except json.JSONDecodeError:
# #         return None


# # def detect_english_mistake(user_text, tutor_answer=None):
# #     """
# #     Detect only genuine errors in the latest user message.
# #     The tutor's answer is intentionally not sent to the detector.
# #     """

# #     extraction_prompt = """
# # You are a strict, careful English mistake detector.

# # Analyze ONLY the user's latest message. Identify only genuine,
# # unambiguous grammar, spelling, or vocabulary errors.

# # Return exactly one JSON object with these fields:
# # {
# #   "has_mistake": false,
# #   "original_sentence": "",
# #   "correction": "",
# #   "explanation": "",
# #   "category": ""
# # }

# # Rules:
# # 1. Do not invent mistakes.
# # 2. Do not classify correct informal English as incorrect.
# # 3. Do not classify short conversational expressions or fragments as errors.
# # 4. Do not treat optional punctuation or capitalization in casual chat
# #    as genuine learning mistakes.
# # 5. Do not save stylistic preferences as mistakes.
# # 6. A correct but informal expression is NOT a mistake.
# # 7. A correct but less natural expression is NOT a mistake.
# # 8. Only identify genuine errors that are useful for English learning.
# # 9. Preserve the user's exact original wording in original_sentence.
# # 10. Do not use a tutor's response or suggested alternative as evidence.
# # 11. If the message contains no clear English error, set has_mistake to false.
# # 12. If the message is mainly not English, set has_mistake to false.
# # 13. Do not mark a sentence wrong merely because another wording is preferred.

# # Use a category such as grammar, spelling, vocabulary, or word_choice.
# # Return JSON only.
# # """

# #     try:
# #         response = client.chat(
# #             model=FAST_MODEL,
# #             format="json",
# #             messages=[
# #                 {
# #                     "role": "system",
# #                     "content": extraction_prompt,
# #                 },
# #                 {
# #                     "role": "user",
# #                     "content": f"User's message:\n{user_text}",
# #                 },
# #             ],
# #         )

# #         content = response.get("message", {}).get("content", "")
# #         data = parse_json_object(content)

# #         if not data or data.get("has_mistake") is not True:
# #             return None

# #         fields = (
# #             "original_sentence",
# #             "correction",
# #             "explanation",
# #             "category",
# #         )

# #         for field in fields:
# #             if (
# #                 not isinstance(data.get(field), str)
# #                 or not data[field].strip()
# #             ):
# #                 return None

# #         if (
# #             normalize(data["original_sentence"])
# #             == normalize(data["correction"])
# #         ):
# #             return None

# #         return data

# #     except Exception as error:
# #         print("[DEBUG] Mistake detection failed:", error)
# #         return None


# # # ============================================================
# # # 10. STRUCTURED MISTAKE MEMORY AND DUE REVIEWS
# # # ============================================================

# # def build_mistake_memory():
# #     saved_mistakes = get_mistakes()

# #     unique_mistakes = []
# #     seen = set()

# #     for row in reversed(saved_mistakes):
# #         original, correction = row[1], row[2]

# #         key = (
# #             normalize(original),
# #             normalize(correction),
# #         )

# #         if key in seen:
# #             continue

# #         seen.add(key)
# #         unique_mistakes.append(row)

# #         if len(unique_mistakes) >= 10:
# #             break

# #     lines = [
# #         "STRUCTURED ENGLISH MISTAKE MEMORY:",
# #         "These are database records, not invented examples.",
# #         "When asked to list saved mistakes, use only these records.",
# #         "Preserve original sentences and corrections exactly.",
# #     ]

# #     for row in unique_mistakes:
# #         (
# #             _,
# #             original,
# #             correction,
# #             explanation,
# #             category,
# #             _,
# #         ) = row

# #         lines.extend([
# #             f"Original: {original}",
# #             f"Correction: {correction}",
# #             f"Explanation: {explanation}",
# #             f"Category: {category}",
# #             "",
# #         ])

# #     if not unique_mistakes:
# #         lines.append("No structured mistakes have been saved.")

# #     return "\n".join(lines), len(unique_mistakes)


# # def build_recurring_mistake_memory():
# #     """Prepare recurring mistakes for personalized English practice."""

# #     recurring = get_recurring_mistakes()

# #     lines = [
# #         "RECURRING MISTAKE ANALYSIS:",
# #         "Use these patterns to personalize explanations and practice.",
# #         "Occurrence counts are saved database records, not guaranteed separate attempts.",
# #     ]

# #     if not recurring:
# #         lines.append("No recurring mistakes identified yet.")

# #     else:
# #         for item in recurring[:5]:
# #             lines.append(
# #                 f"Original: {item['original']} | "
# #                 f"Correction: {item['correction']} | "
# #                 f"Category: {item['category']} | "
# #                 f"Saved records: {item['occurrences']}"
# #             )

# #     return "\n".join(lines)


# # def build_due_review_context(limit=2):
# #     """Return distinct due mistakes for Python-managed review selection."""

# #     candidates = get_due_mistakes(limit=1000)

# #     due_mistakes = []
# #     seen = set()

# #     for row in candidates:
# #         key = (
# #             normalize(row[1]),
# #             normalize(row[2]),
# #         )

# #         if not key[0] or not key[1] or key in seen:
# #             continue

# #         seen.add(key)
# #         due_mistakes.append(row)

# #         if len(due_mistakes) >= limit:
# #             break

# #     if not due_mistakes:
# #         return "No scheduled mistake reviews are due.", []

# #     lines = [
# #         "SCHEDULED ENGLISH REVIEWS (application-managed):",
# #         "These saved mistakes are due for review.",
# #         "Python selects and displays a review only when the learner has an active review session.",
# #         "Do not ask a review question yourself.",
# #         "Do not reveal corrections unless the learner asks for help.",
# #     ]

# #     for row in due_mistakes:
# #         (
# #             mistake_id,
# #             original,
# #             correction,
# #             explanation,
# #             category,
# #             created_at,
# #             next_review_at,
# #             review_count,
# #             correct_streak,
# #             correct_count,
# #             wrong_count,
# #             last_reviewed_at,
# #             last_review_result,
# #         ) = row

# #         lines.extend([
# #             "",
# #             f"Internal review ID: {mistake_id}",
# #             f"Original mistake: {original}",
# #             f"Expected correction: {correction}",
# #             f"Explanation: {explanation}",
# #             f"Category: {category}",
# #             f"Previous attempts: {review_count}",
# #             f"Correct answers: {correct_count}",
# #             f"Incorrect answers: {wrong_count}",
# #         ])

# #     return "\n".join(lines), due_mistakes


# # # ============================================================
# # # 11. REVIEW HELP AND ANSWER EVALUATION
# # # ============================================================

# # def looks_like_review_help_request(message):
# #     """Recognize clear requests for help with a pending review."""

# #     stripped = normalize(message)

# #     patterns = [
# #         r"\brepeat\b",
# #         r"\bsay that again\b",
# #         r"\bwhat was the sentence\b",
# #         r"\bwhat sentence (do|did|should|must|need to)\b",
# #         r"\bwhich sentence\b",
# #         r"\bgive me a hint\b",
# #         r"\bhelp me\b",
# #         r"\bexplain (it|that|the sentence|the question)\b",
# #         r"\bi (do not|don't|dont) remember\b",
# #         r"\bi (do not|don't|dont) understand\b",
# #         r"\bcan we skip\b",
# #         r"\bwhat do i need to correct\b",
# #         r"\btell me (the )?(sentence|question)\b",
# #     ]

# #     return any(
# #         re.search(pattern, stripped)
# #         for pattern in patterns
# #     )


# # def find_mistake_by_id(mistake_id):
# #     """Find a saved mistake by its database ID."""

# #     for row in get_mistakes():
# #         if row[0] == mistake_id:
# #             return row

# #     return None


# # def evaluate_review_answer(user_answer, mistake):
# #     """Return (correct, feedback), or (None, error_message) on failure."""

# #     original = mistake[1]
# #     correction = mistake[2]
# #     explanation = mistake[3]

# #     prompt = f"""
# # Evaluate the learner's answer to an English review.

# # Saved original mistake: {original}
# # Expected correction: {correction}
# # Rule/explanation: {explanation}
# # Learner's answer: {user_answer}

# # Judge whether the answer correctly demonstrates the target rule.
# # Accept equivalent wording if it demonstrates the same rule and meaning.
# # Return one JSON object only:
# # {{"correct": true, "feedback": "Short, learner-friendly feedback"}}
# # The correct value must be a JSON boolean, not a string.
# # """

# #     last_error = "The model returned an empty or invalid response."

# #     for attempt in range(2):
# #         try:
# #             response = client.chat(
# #                 model=FAST_MODEL,
# #                 format="json",
# #                 messages=[
# #                     {
# #                         "role": "system",
# #                         "content": prompt,
# #                     },
# #                     {
# #                         "role": "user",
# #                         "content": "Evaluate the answer now.",
# #                     },
# #                 ],
# #             )

# #             content = response.get("message", {}).get("content", "")
# #             data = parse_json_object(content)

# #             if data and isinstance(data.get("correct"), bool):
# #                 feedback = data.get("feedback", "")

# #                 if not isinstance(feedback, str):
# #                     feedback = ""

# #                 return data["correct"], feedback.strip()

# #             last_error = (
# #                 f"Invalid evaluator response: {content[:200]!r}"
# #             )

# #         except Exception as error:
# #             last_error = str(error)

# #     return None, last_error


# # # ============================================================
# # # 12. RUNTIME TOPIC INTEGRATION
# # # ============================================================

# # def update_conversation_topic(history):
# #     """
# #     Update the saved conversation topic using recent conversation history.

# #     If the conversation continues, preserve the previous main topic
# #     and merge newly detected subtopics.

# #     If the learner changes subjects, save the new topic.
# #     """

# #     previous_topic = get_conversation_topic()

# #     previous_main_topic = previous_topic["main_topic"]
# #     previous_subtopics = previous_topic["subtopics"]

# #     if not isinstance(previous_subtopics, list):
# #         previous_subtopics = []

# #     topic_result = detect_conversation_topic(
# #         history,
# #         current_topic=previous_main_topic,
# #     )

# #     # If detection fails or confidence is low, keep the previous topic.
# #     if (
# #         not topic_result
# #         or topic_result["confidence"] < 0.65
# #         or topic_result["main_topic"].casefold() == "unknown"
# #     ):
# #         print(
# #             "[DEBUG] Topic detection was uncertain. "
# #             "Keeping the previous topic."
# #         )

# #         return get_conversation_topic()

# #     detected_topic = normalize_topic(
# #         topic_result["main_topic"]
# #     )

# #     detected_subtopics = topic_result["subtopics"]

# #     if topic_result["is_continuation"] and previous_main_topic:

# #         # Keep the previous main topic during a continuation.
# #         main_topic = normalize_topic(previous_main_topic)

# #         # Merge old and new subtopics without duplicates.
# #         merged_subtopics = previous_subtopics + detected_subtopics

# #         unique_subtopics = []
# #         seen_subtopics = set()

# #         for subtopic in merged_subtopics:
# #             normalized_subtopic = str(subtopic).strip()
# #             key = normalized_subtopic.casefold()

# #             if normalized_subtopic and key not in seen_subtopics:
# #                 seen_subtopics.add(key)
# #                 unique_subtopics.append(normalized_subtopic)

# #         subtopics = unique_subtopics[-10:]

# #         print("[DEBUG] Continuing existing conversation topic.")

# #     else:

# #         # A genuine topic change: start a new topic context.
# #         main_topic = detected_topic
# #         subtopics = detected_subtopics

# #         print("[DEBUG] New conversation topic detected.")

# #     if main_topic:
# #         save_conversation_topic(
# #             main_topic,
# #             subtopics,
# #         )

# #     return get_conversation_topic()


# # def build_conversation_topic_context(topic_data):
# #     """Format the saved conversation topic for the tutor."""

# #     if not topic_data or not topic_data.get("main_topic"):
# #         return ""

# #     main_topic = topic_data["main_topic"]
# #     subtopics = topic_data.get("subtopics", [])

# #     if not isinstance(subtopics, list):
# #         subtopics = []

# #     lines = [
# #         "CURRENT CONVERSATION TOPIC:",
# #         f"Main topic: {main_topic}",
# #     ]

# #     if subtopics:
# #         lines.append(
# #             "Related subtopics: " + ", ".join(subtopics)
# #         )

# #     lines.extend([
# #         "",
# #         "TOPIC CONTINUITY RULES:",
# #         "- Understand the latest message in the context of this topic.",
# #         "- Short follow-up questions may refer to earlier messages.",
# #         "- Do not treat every new message as an unrelated topic.",
# #         "- Preserve the main topic unless the learner clearly changes subjects.",
# #         "- Use relevant vocabulary from this topic when appropriate.",
# #     ])

# #     return "\n".join(lines)


# # # ============================================================
# # # 13. MAIN CONVERSATION LOOP
# # # ============================================================

# # def main():
# #     init_db()
# #     init_tutor_state()

# #     print("\nEnglish Tutor is ready!")
# #     print("Your conversation history and saved mistakes are available.")

# #     # Remind the learner about an unfinished review without activating it.
# #     startup_review_id = get_active_review_id()

# #     if startup_review_id is not None:
# #         pending_review = find_mistake_by_id(startup_review_id)

# #         if pending_review:
# #             print("\n" + "=" * 60)
# #             print("🔥 YOUR ENGLISH PROGRESS IS WAITING FOR YOU! 🔥")
# #             print("=" * 60)
# #             print("\nYou have an unfinished English review.")
# #             print("Remember: Every mistake is an opportunity to become better.")
# #             print("Real progress comes from practicing, making mistakes,")
# #             print("learning from them, and never giving up!")

# #             print("\n💪 Don't leave your progress unfinished.")
# #             print("Take a moment, challenge yourself, and prove what you have learned!")

# #             print(f'\nYour pending sentence:\n"{pending_review[1]}"')

# #             print("\n👉 Type 'resume review' to continue your review.")
# #             print("Your English journey continues one step at a time!")
# #             print("=" * 60)

# #         else:
# #             print(
# #                 "\nAn unfinished review was found, "
# #                 "but its saved mistake is unavailable."
# #             )

# #     print("\nType 'exit' to close the tutor.\n")

# #     while True:
# #         message = input("You: ").strip()

# #         if message.lower() == "exit":
# #             print("Goodbye! Your conversation has been saved.")
# #             break

# #         if not message:
# #             continue

# #         try:
# #             review_feedback = ""

# #             active_review_id = get_active_review_id()
# #             review_session_active = is_review_session_active()
# #             review_answer = extract_review_answer(message)

# #             review_was_scored = False
# #             review_help_requested = False

# #             pause_requested = wants_to_pause_reviews(message)
# #             start_requested = wants_to_start_reviews(message)

# #             # Initialize all contexts for the current message.
# #             semantic_vocabulary_context = ""
# #             conversation_topic_context = ""

# #             # Vocabulary extraction remains unchanged.
# #             # Topic-aware retrieval will happen later, after history is loaded.
# #             if not (
# #                 pause_requested
# #                 or start_requested
# #                 or review_answer is not None
# #             ):
# #                 extract_vocabulary(message, "Learner")

# #             # ----------------------------------------------------
# #             # REVIEW SESSION CONTROL
# #             # ----------------------------------------------------

# #             if pause_requested:
# #                 set_review_session_active(False)
# #                 review_session_active = False

# #                 review_feedback = (
# #                     "\nREVIEW SESSION PAUSED:\n"
# #                     "The learner has chosen to pause reviews. Respect this choice. "
# #                     "Do not display a review or reminder. Continue the conversation "
# #                     "normally. Keep any unfinished review saved for later.\n"
# #                 )

# #                 print(
# #                     "[DEBUG] Review session paused; "
# #                     "pending review preserved."
# #                 )

# #             elif start_requested:
# #                 set_review_session_active(True)
# #                 review_session_active = True

# #                 review_feedback = (
# #                     "\nREVIEW SESSION STARTED OR RESUMED:\n"
# #                     "The learner explicitly asked to start or resume reviews. "
# #                     "Python will provide the pending review or select a due review "
# #                     "after the normal answer. Do not create a review yourself.\n"
# #                 )

# #                 print("[DEBUG] Review session activated.")

# #             active_review_id = get_active_review_id()

# #             if (
# #                 (review_session_active or review_answer is not None)
# #                 and active_review_id is not None
# #             ):

# #                 if review_answer is not None:
# #                     set_review_session_active(True)
# #                     review_session_active = True

# #                 active_review = find_mistake_by_id(active_review_id)

# #                 if active_review is None:
# #                     set_active_review_id(None)
# #                     active_review_id = None

# #                     print(
# #                         "[DEBUG] Active review no longer exists; "
# #                         "cleared its ID."
# #                     )

# #                 elif review_answer is not None:

# #                     result, feedback = evaluate_review_answer(
# #                         review_answer,
# #                         active_review,
# #                     )

# #                     if result is not None:
# #                         record_review_result(
# #                             active_review_id,
# #                             result,
# #                         )

# #                         review_was_scored = True

# #                         if result:
# #                             set_active_review_id(None)
# #                             active_review_id = None

# #                             print(
# #                                 "[DEBUG] Review completed successfully."
# #                             )

# #                         else:
# #                             print(
# #                                 "[DEBUG] Incorrect answer. "
# #                                 "Keeping the same review ID for retry."
# #                             )

# #                         review_feedback += (
# #                             "\nRESULT OF THE JUST-ANSWERED REVIEW:\n"
# #                             f"Recorded result: "
# #                             f"{'correct' if result else 'incorrect'}.\n"
# #                             f"Evaluator feedback: "
# #                             f"{feedback or 'No extra feedback provided.'}\n"
# #                             "Acknowledge this result accurately. Do not claim mastery "
# #                             "from one correct answer.\n"
# #                         )

# #                         if result is False:
# #                             review_feedback += (
# #                                 "\nSTRICT REVIEW RETRY INSTRUCTION:\n"
# #                                 "The learner's answer is incorrect.\n"
# #                                 "Explain the specific error briefly and kindly.\n"
# #                                 "Ask the learner to correct the SAME original sentence again.\n"
# #                                 "Do not ask whether the learner wants another sentence.\n"
# #                                 "Do not offer to move to a different review.\n"
# #                                 "Do not introduce a new review question.\n"
# #                                 "The current review remains active.\n"
# #                             )

# #                         print(
# #                             "[DEBUG] Review result recorded:",
# #                             "correct" if result else "incorrect",
# #                         )

# #                     else:
# #                         review_feedback += (
# #                             "\nREVIEW EVALUATION STATUS:\n"
# #                             "The evaluator could not validate the answer. Do not "
# #                             "claim it was recorded. Ask the learner to retry using "
# #                             "the exact review-answer prefix.\n"
# #                         )

# #                         print(
# #                             "[DEBUG] Review evaluation failed:",
# #                             feedback,
# #                         )

# #                 elif not start_requested:
# #                     set_review_session_active(False)
# #                     review_session_active = False

# #                     review_feedback += (
# #                         "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
# #                         "The latest message is ordinary conversation, not a review "
# #                         "answer. Answer it naturally. Do not score, display, or "
# #                         "remind the learner about the pending review. Preserve it "
# #                         "for a later explicit resume request.\n"
# #                     )

# #                     print(
# #                         "[DEBUG] Ordinary message detected; "
# #                         "review paused without scoring."
# #                     )

# #             elif review_answer is not None and not review_session_active:
# #                 review_feedback += (
# #                     "\nNO ACTIVE REVIEW:\n"
# #                     "The learner submitted a review-answer prefix, but there is no "
# #                     "active review session. Do not claim that an answer was scored. "
# #                     "Explain briefly that they can ask to resume reviews first.\n"
# #                 )

# #             # ----------------------------------------------------
# #             # SAVE MESSAGE AND LOAD CONVERSATION HISTORY
# #             # ----------------------------------------------------

# #             save_message("user", message)

# #             history = get_chat_history(limit=30)

# #             # ----------------------------------------------------
# #             # NEW RUNTIME INTEGRATION: TOPIC DETECTION
# #             # ----------------------------------------------------

# #             if not (
# #                 pause_requested
# #                 or start_requested
# #                 or review_answer is not None
# #             ):

# #                 # Detect the current topic using recent conversation history.
# #                 topic_data = update_conversation_topic(history)

# #                 # Prepare the topic context for Groq.
# #                 conversation_topic_context = (
# #                     build_conversation_topic_context(topic_data)
# #                 )

# #                 # Retrieve vocabulary using BOTH semantic similarity
# #                 # and the current conversation topic.
# #                 current_topic = topic_data.get("main_topic")

# #                 semantic_vocabulary_context = (
# #                     build_semantic_vocabulary_context(
# #                         text=message,
# #                         topic=current_topic,
# #                         limit=5,
# #                     )
# #                 )

# #             # ----------------------------------------------------
# #             # LOAD LEARNER MEMORY AND PROGRESS
# #             # ----------------------------------------------------

# #             mistake_memory, mistake_count = build_mistake_memory()

# #             recurring_memory = build_recurring_mistake_memory()

# #             review_context, due_mistakes = build_due_review_context(
# #                 limit=2
# #             )

# #             stats = get_learning_stats()

# #             progress_context = (
# #                 "\nLEARNING STATISTICS:\n"
# #                 f"Saved mistakes: {stats['total_mistakes']}\n"
# #                 f"Correct review answers: {stats['correct_answers']}\n"
# #                 f"Incorrect review answers: {stats['wrong_answers']}\n"
# #                 f"Reviews due: {stats['due_reviews']}\n"
# #                 f"Review session active: {review_session_active}\n"
# #             )

# #             # ----------------------------------------------------
# #             # BUILD GROQ MESSAGES
# #             # ----------------------------------------------------

# #             messages = [{
# #                 "role": "system",
# #                 "content": (
# #                     SYSTEM_PROMPT
# #                     + "\n\n" + mistake_memory
# #                     + "\n\n" + recurring_memory
# #                     + "\n\n" + progress_context
# #                     + "\n\n" + conversation_topic_context
# #                     + "\n\n" + semantic_vocabulary_context
# #                     + "\n\n" + review_feedback
# #                     + "\n\nAPPLICATION RULE:\n"
# #                     "Do not generate review markers, reminders, or scheduled quiz "
# #                     "questions. Python alone manages reviews. Answer the user's "
# #                     "latest message first. Never claim a review was scored unless "
# #                     "the application explicitly provides that result."
# #                 ),
# #             }]

# #             # Do not send old review conversations when starting/resuming.
# #             if not start_requested:
# #                 for role, content in history[-10:]:
# #                     if role in ("user", "assistant"):
# #                         messages.append({
# #                             "role": role,
# #                             "content": content,
# #                         })

# #             if start_requested:
# #                 messages.append({
# #                     "role": "user",
# #                     "content": message,
# #                 })

# #             print(
# #                 f"\n[DEBUG] History messages: {len(history)} | "
# #                 f"Unique mistakes: {mistake_count} | "
# #                 f"Due reviews: {len(due_mistakes)} | "
# #                 f"Review session active: {review_session_active}"
# #             )

# #             print(
# #                 "[DEBUG] Current conversation topic:",
# #                 get_conversation_topic()["main_topic"],
# #             )

# #             # ----------------------------------------------------
# #             # GENERATE MAIN TUTOR RESPONSE
# #             # ----------------------------------------------------

# #             raw_answer = generate_tutor_response(messages)

# #             print(
# #                 "\n========== TOPIC CONTEXT SENT TO GROQ =========="
# #             )
# #             print(conversation_topic_context)
# #             print("================================================\n")

# #             print(
# #                 "\n========== HYBRID VOCABULARY CONTEXT SENT TO GROQ =========="
# #             )
# #             print(semantic_vocabulary_context)
# #             print("============================================================\n")

# #             # ----------------------------------------------------
# #             # REVIEW SELECTION
# #             # ----------------------------------------------------

# #             next_active_review_id = get_active_review_id()

# #             if (
# #                 review_session_active
# #                 and start_requested
# #                 and next_active_review_id is not None
# #             ):

# #                 pending_mistake = find_mistake_by_id(
# #                     next_active_review_id
# #                 )

# #                 if pending_mistake is not None:
# #                     raw_answer = raw_answer.rstrip() + (
# #                         "\n\nResuming your pending review: "
# #                         "How would you correct this sentence?\n"
# #                         f'“{pending_mistake[1]}”\n'
# #                         "When you are ready, begin your answer with: "
# #                         "'My answer to the review is:'"
# #                     )

# #             elif (
# #                 review_session_active
# #                 and next_active_review_id is None
# #                 and due_mistakes
# #             ):

# #                 selected_review = due_mistakes[0]
# #                 next_active_review_id = selected_review[0]

# #                 raw_answer = raw_answer.rstrip() + (
# #                     "\n\nQuick review: How would you correct this sentence?\n"
# #                     f'“{selected_review[1]}”\n'
# #                     "When you are ready, begin your answer with: "
# #                     "'My answer to the review is:'"
# #                 )

# #                 print(
# #                     "[DEBUG] Python selected due review ID:",
# #                     next_active_review_id,
# #                 )

# #             set_active_review_id(next_active_review_id)

# #             print(
# #                 "[DEBUG] Active review ID:",
# #                 get_active_review_id(),
# #             )

# #             # ----------------------------------------------------
# #             # SAVE TUTOR RESPONSE
# #             # ----------------------------------------------------

# #             answer = raw_answer.strip()

# #             if not start_requested and not pause_requested:
# #                 extract_vocabulary(answer, "Tutor")

# #             print("\nTutor:", answer, "\n")

# #             save_message("assistant", answer)

# #             # ----------------------------------------------------
# #             # DETECT AND SAVE GENUINE ENGLISH MISTAKES
# #             # ----------------------------------------------------

# #             is_review_control_message = (
# #                 start_requested
# #                 or pause_requested
# #                 or review_answer is not None
# #                 or review_help_requested
# #             )

# #             if not is_review_control_message:
# #                 mistake = detect_english_mistake(message)

# #                 if mistake:
# #                     save_mistake_if_new(mistake)

# #             # ----------------------------------------------------
# #             # VOCABULARY PROGRESS
# #             # ----------------------------------------------------

# #             vocabulary_items = get_vocabulary()
# #             vocabulary_count = len(vocabulary_items)

# #             print("\n" + "=" * 45)
# #             print("VOCABULARY PROGRESS")
# #             print("=" * 45)

# #             print(
# #                 f"You have learned {vocabulary_count} "
# #                 "words and expressions so far."
# #             )

# #             print("Would you like to practice remembering them?")
# #             print("=" * 45)

# #         except Exception as error:
# #             print("An error occurred:", error)
# #             print("Check your Gemini API key, model name, and database.")


# # if __name__ == "__main__":
# #     main()




























































# import os
# import json
# import time
# import re
# import sqlite3
# from pathlib import Path

# from dotenv import load_dotenv
# from google import genai
# from google.genai import types
# from groq import Groq

# from memory import (
#     init_db,
#     create_conversation_session,
#     end_conversation_session,
#     save_message,
#     save_learning_event,
#     get_chat_history,
#     save_mistake,
#     get_mistakes,
#     get_due_mistakes,
#     record_review_result,
#     get_learning_stats,
#     get_recurring_mistakes,
#     save_vocabulary,
#     get_vocabulary,
#     search_vocabulary,
#     update_vocabulary,
#     delete_vocabulary,
#     search_semantic_vocabulary,
#     normalize_topic,
#     hybrid_retrieve_vocabulary,
# )


# # ============================================================
# # 1. CONNECT TO GEMINI AND GROQ
# # ============================================================

# load_dotenv()

# api_key = os.getenv("GEMINI_API_KEY")
# groq_api_key = os.getenv("GROQ_API_KEY")

# if not api_key:
#     raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

# if not groq_api_key:
#     raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")

# FAST_MODEL = "gemini-3.1-flash-lite"
# GROQ_MODEL = "qwen/qwen3.8-27b"

# DB_PATH = Path(__file__).parent / "learner_memory.db"

# _gemini = genai.Client(
#     api_key=api_key,
#     http_options=types.HttpOptions(timeout=60_000),
# )

# _groq = Groq(api_key=groq_api_key)


# class GeminiChat:
#     """Drop-in replacement for ollama.Client.chat()."""

#     def chat(self, model, messages, format=None):
#         system_parts = [
#             m["content"] for m in messages
#             if m["role"] == "system"
#         ]

#         contents = []

#         for m in messages:
#             if m["role"] == "system":
#                 continue

#             role = "model" if m["role"] == "assistant" else "user"

#             contents.append(
#                 types.Content(
#                     role=role,
#                     parts=[types.Part(text=m["content"])]
#                 )
#             )

#         if not contents:
#             contents = [
#                 types.Content(
#                     role="user",
#                     parts=[
#                         types.Part(
#                             text="Respond to the instructions above."
#                         )
#                     ],
#                 )
#             ]

#         config = types.GenerateContentConfig(
#             system_instruction="\n\n".join(system_parts) or None,
#             response_mime_type=(
#                 "application/json" if format == "json" else None
#             ),
#         )

#         start = time.time()
#         max_attempts = 5

#         for attempt in range(max_attempts):
#             try:
#                 print("[LLM CALL] Generating tutor response...")

#                 response = _gemini.models.generate_content(
#                     model=model,
#                     contents=contents,
#                     config=config,
#                 )

#                 print(
#                     f"[TIMING] {model}: "
#                     f"{time.time() - start:.1f}s"
#                 )

#                 return {
#                     "message": {
#                         "role": "assistant",
#                         "content": response.text or "",
#                     }
#                 }

#             except Exception as error:
#                 text = str(error)

#                 retryable = any(
#                     code in text
#                     for code in (
#                         "503",
#                         "504",
#                         "429",
#                         "500",
#                         "UNAVAILABLE",
#                         "DEADLINE_EXCEEDED",
#                     )
#                 )

#                 if not retryable or attempt == max_attempts - 1:
#                     raise

#                 wait = 2 ** attempt
#                 print(f"[Gemini busy, retrying in {wait}s...]")
#                 time.sleep(wait)


# client = GeminiChat()


# # ============================================================
# # GROQ — MAIN TUTOR RESPONSE
# # ============================================================

# def generate_tutor_response(messages):
#     """
#     Generate the main tutor response using Groq.
#     All background tasks continue using Gemini.
#     """

#     start = time.time()

#     print("[LLM CALL] Generating tutor response with Groq...")

#     response = _groq.chat.completions.create(
#         model=GROQ_MODEL,
#         messages=messages,
#         temperature=0.4,
#         max_completion_tokens=1500,
#     )

#     content = response.choices[0].message.content or ""

#     print(
#         f"[TIMING] {GROQ_MODEL}: "
#         f"{time.time() - start:.1f}s"
#     )

#     return content


# # ============================================================
# # 2. VOCABULARY EXTRACTION
# # ============================================================

# def extract_vocabulary(
#     text,
#     source,
#     current_topic=None,
#     subtopics=None,
#     message_id=None,
#     session_id=None,
# ):
#     """
#     Extract up to 5 useful English vocabulary items
#     from learner or tutor messages.

#     current_topic and subtopics (optional) tell the extractor what the
#     conversation is about, so saved vocabulary gets the right topic.
#     """

#     topic_context = ""

#     if current_topic:
#         topic_context += f"\n    Main conversation topic: {current_topic}"

#     if subtopics:
#         topic_context += (
#             "\n    Current subtopics: " + ", ".join(subtopics)
#         )

#     if topic_context:
#         topic_context += """

#     TOPIC RULES:
#     - Use the main conversation topic as the preferred topic
#       for vocabulary that genuinely belongs to this discussion.
#     - Do not assign unrelated vocabulary to this topic.
#     - If an expression clearly belongs to another subject,
#       assign the more accurate topic instead.
# """

#     prompt = f"""
#     You are an experienced English vocabulary teacher.
#     Your task is to identify genuinely useful vocabulary
#     that helps an English learner improve their language.

#     Message source: {source}
#     Message: {text}
#     {topic_context}

#     STRICT SELECTION RULES:

#     1. Extract only vocabulary that actually appears
#        in the message. Never invent terms.

#     2. Prioritize:
#        - Intermediate and advanced vocabulary.
#        - Useful phrasal verbs.
#        - Common and meaningful collocations.
#        - Idioms and figurative expressions.
#        - Natural expressions useful in real conversations.
#        - Technical or professional vocabulary.

#     3. DO NOT extract basic or obvious language, including:
#        - Greetings: hello, hi, hey there, good morning.
#        - Simple polite expressions: thank you, please, you're welcome.
#        - Basic everyday words: good, nice, happy, sad, big, small.
#        - Simple conversational phrases: how are you, see you later.
#        - Basic words that an English learner is very likely
#          to know already.

#     4. Do not save a word or expression simply because
#        it appears in the message.
#        It must have genuine learning value.

#     5. Prefer vocabulary at approximately B1 level or above.
#        However, a lower-level word may be selected if it has
#        important technical, professional, or contextual value.

#     6. Do not classify every multi-word item as an expression.
#        Use the most accurate category.

#     7. Select from these five item types ONLY:
#        - word
#        - expression
#        - phrasal verb
#        - idiom
#        - collocation

#     8. Provide the grammatical class:
#        noun, verb, adjective, adverb, noun phrase,
#        verb phrase, adjective phrase, etc.

#     9. Provide both Arabic and English meanings.

#     10. Provide a clear English definition.

#     11. Provide a natural example sentence.

#     12. Provide useful synonyms and a relevant topic.

#     13. Avoid duplicate terms and basic vocabulary.

#     14. Return fewer than 5 items if necessary.
#         If the message contains no genuinely useful vocabulary,
#         return an empty vocabulary array.

#     Return ONLY valid JSON in this format:

#     {{
#         "vocabulary": [
#             {{
#                 "term": "overcome obstacles",
#                 "item_type": "collocation",
#                 "grammatical_class": "verb phrase",
#                 "meaning_ar": "التغلب على العقبات",
#                 "meaning_en": "To successfully deal with difficulties",
#                 "definition_en": "To succeed in dealing with problems or challenges.",
#                 "example": "She managed to overcome several obstacles.",
#                 "synonyms": "surmount difficulties, get past challenges",
#                 "topic": "Personal Development"
#             }}
#         ]
#     }}
#     """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             messages=[{"role": "user", "content": prompt}],
#             format="json",
#         )

#         content = response["message"]["content"]

#         print("[DEBUG] Vocabulary raw response:", repr(content))

#         content = content.strip()

#         if content.startswith("```"):
#             content = (
#                 content.removeprefix("```json")
#                 .removeprefix("```")
#             )
#             content = content.removesuffix("```").strip()

#         data = json.loads(content)

#         if not isinstance(data, dict):
#             print("[Vocabulary skipped] Response is not a JSON object.")
#             return

#         allowed_types = {
#             "word",
#             "expression",
#             "phrasal verb",
#             "idiom",
#             "collocation",
#         }

#         vocabulary = data.get("vocabulary", [])

#         if not isinstance(vocabulary, list):
#             print("[Vocabulary skipped] Invalid vocabulary format.")
#             return

#         for item in vocabulary[:5]:

#             if not isinstance(item, dict):
#                 print(
#                     f"[Vocabulary skipped] Invalid item structure: {item!r}"
#                 )
#                 continue

#             if item.get("item_type") not in allowed_types:
#                 print(
#                     f"[Vocabulary skipped] Invalid item type: "
#                     f"{item.get('item_type')}"
#                 )
#                 continue

#             if not all(
#                 item.get(field)
#                 for field in ("term", "meaning_ar")
#             ):
#                 print("[Vocabulary skipped] Missing required fields.")
#                 continue

#             save_vocabulary(
#                 term=item["term"],
#                 item_type=item["item_type"],
#                 meaning_ar=item["meaning_ar"],
#                 definition_en=item.get("definition_en"),
#                 example=item.get("example"),
#                 synonyms=item.get("synonyms"),
#                 topic=item.get("topic"),
#                 source=source,
#                 grammatical_class=item.get("grammatical_class"),
#                 meaning_en=item.get("meaning_en"),
#                 message_id=message_id,
#                 session_id=session_id,
#             )

#     except Exception as e:
#         print(f"[Vocabulary extraction error] {e}")


# # ============================================================
# # 3. TOPIC DETECTION
# # ============================================================

# def detect_conversation_topic(history, current_topic=None):
#     """
#     Detect the main topic from recent conversation context.
#     Distinguish topic continuation from a genuine topic change.
#     """

#     if not history:
#         return None

#     conversation = "\n".join(
#         f"{role}: {content}"
#         for role, content in history[-10:]
#         if role in ("user", "assistant")
#     )

#     prompt = f"""
# You are a conversation topic detection engine.

# Analyze the recent conversation and identify what the user
# is currently talking about.

# Previous known topic:
# {current_topic or "None"}

# Recent conversation:
# {conversation}

# RULES:

# 1. Identify the user's current main topic.
# 2. Identify up to 5 relevant subtopics.
# 3. Use the conversation context to understand short messages
#    such as "How does it work?" or "What about that?".
# 4. If the user continues discussing the previous topic,
#    preserve that topic.
# 5. If the user clearly changes subjects, identify the new topic.
# 6. Do not confuse a technical example with the main topic.
# 7. Do not invent topics unsupported by the conversation.
# 8. If the topic is unclear, return "Unknown".
# 9. Set is_continuation to true only when the current topic
#    continues the previous topic.
# 10. Confidence must be between 0 and 1.

# Return ONLY valid JSON:

# {{
#     "main_topic": "PID Control",
#     "subtopics": ["Siemens PLC", "Process Automation"],
#     "is_continuation": true,
#     "confidence": 0.94
# }}
# """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             format="json",
#             messages=[
#                 {"role": "user", "content": prompt}
#             ],
#         )

#         content = response["message"]["content"]
#         data = parse_json_object(content)

#         if not isinstance(data, dict):
#             return None

#         main_topic = data.get("main_topic")
#         subtopics = data.get("subtopics")
#         continuation = data.get("is_continuation")
#         confidence = data.get("confidence")

#         if not isinstance(main_topic, str) or not main_topic.strip():
#             return None

#         if not isinstance(subtopics, list):
#             return None

#         if not isinstance(continuation, bool):
#             return None

#         if (
#             not isinstance(confidence, (int, float))
#             or isinstance(confidence, bool)
#             or not 0 <= confidence <= 1
#         ):
#             return None

#         return {
#             "main_topic": main_topic.strip(),
#             "subtopics": [
#                 item.strip()
#                 for item in subtopics[:5]
#                 if isinstance(item, str) and item.strip()
#             ],
#             "is_continuation": continuation,
#             "confidence": float(confidence),
#         }

#     except Exception as error:
#         print(f"[Topic detection error] {error}")
#         return None


# # ============================================================
# # 4. TOPIC-AWARE VOCABULARY RETRIEVAL
# # ============================================================

# def build_semantic_vocabulary_context(
#     text,
#     topic=None,
#     subtopics=None,
#     limit=5,
# ):
#     """
#     Retrieve vocabulary using the main topic, subtopics,
#     and semantic similarity.
#     """

#     if not text or not text.strip():
#         return ""

#     try:
#         normalized_topic = normalize_topic(topic) if topic else None

#         results = hybrid_retrieve_vocabulary(
#             query=text,
#             topic=normalized_topic,
#             subtopics=subtopics or [],
#             limit=limit,
#         )

#         if not results:
#             return ""

#         lines = [
#             "RELEVANT VOCABULARY FROM THE LEARNER'S MEMORY:",
#             f"Current conversation topic: {normalized_topic or 'Unknown'}",
#             "These results were retrieved using semantic similarity "
#             "and topic relevance.",
#             "Use an expression only when it genuinely fits the answer "
#             "and sounds natural.",
#             "Do not force them into the answer.",
#         ]

#         for item in results:
#             similarity = item.get("similarity", 0.0)

#             lines.append(
#                 f"- {item['term']} "
#                 f"(similarity: {similarity:.3f})"
#             )

#             if item.get("topic"):
#                 lines.append(f"  Topic: {item['topic']}")

#             if item.get("meaning_en"):
#                 lines.append(f"  Meaning: {item['meaning_en']}")

#             if item.get("meaning_ar"):
#                 lines.append(f"  Arabic meaning: {item['meaning_ar']}")

#             if item.get("example"):
#                 lines.append(f"  Example: {item['example']}")

#             if item.get("retrieval_sources"):
#                 lines.append(
#                     "  Retrieved through: "
#                     + ", ".join(item["retrieval_sources"])
#                 )

#         return "\n".join(lines)

#     except Exception as error:
#         print(
#             f"[WARNING] Hybrid vocabulary retrieval failed: {error}"
#         )
#         return ""


# # ============================================================
# # 5. PERSISTENT REVIEW AND TOPIC STATE
# # ============================================================

# def init_tutor_state():
#     with sqlite3.connect(DB_PATH) as connection:
#         connection.execute("""
#             CREATE TABLE IF NOT EXISTS tutor_state (
#                 key TEXT PRIMARY KEY,
#                 value TEXT
#             )
#         """)

#         connection.execute("""
#             INSERT OR IGNORE INTO tutor_state (key, value)
#             VALUES ('active_review_id', '')
#         """)

#         connection.execute("""
#             INSERT OR IGNORE INTO tutor_state (key, value)
#             VALUES ('review_session_active', '0')
#         """)


# def get_state_value(key, default=""):
#     with sqlite3.connect(DB_PATH) as connection:
#         row = connection.execute(
#             "SELECT value FROM tutor_state WHERE key = ?",
#             (key,),
#         ).fetchone()

#     return row[0] if row else default


# def set_state_value(key, value):
#     with sqlite3.connect(DB_PATH) as connection:
#         connection.execute("""
#             INSERT INTO tutor_state (key, value)
#             VALUES (?, ?)
#             ON CONFLICT(key) DO UPDATE SET value = excluded.value
#         """, (key, str(value)))


# def get_conversation_topic():
#     main_topic = get_state_value("main_topic", "")
#     subtopics = get_state_value("subtopics", "[]")

#     try:
#         subtopics = json.loads(subtopics)
#     except (json.JSONDecodeError, TypeError):
#         subtopics = []

#     if not isinstance(subtopics, list):
#         subtopics = []

#     return {
#         "main_topic": main_topic or None,
#         "subtopics": subtopics,
#     }


# def save_conversation_topic(main_topic, subtopics):
#     set_state_value("main_topic", main_topic or "")
#     set_state_value("subtopics", json.dumps(subtopics or []))


# def get_active_review_id():
#     value = get_state_value("active_review_id", "")

#     if not value:
#         return None

#     try:
#         return int(value)
#     except (TypeError, ValueError):
#         return None


# def set_active_review_id(review_id):
#     value = "" if review_id is None else str(int(review_id))
#     set_state_value("active_review_id", value)


# def is_review_session_active():
#     return get_state_value("review_session_active", "0") == "1"


# def set_review_session_active(active):
#     set_state_value(
#         "review_session_active",
#         "1" if active else "0",
#     )


# # ============================================================
# # 6. REVIEW SESSION INTENT
# # ============================================================

# def wants_to_start_reviews(message):
#     text = normalize(message).strip()

#     patterns = [
#         r"\b(start|begin|resume|continue|return to)\s+(my\s+|the\s+|our\s+)?(english\s+)?reviews?\b",

#         r"\b(let us|let'?s)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

#         r"\b(can we|could we|shall we)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

#         r"\bi (want|would like|wanna)\s+to\s+(start|begin|do|continue|resume|return to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

#         r"^(let\s+s|let'?s|let us)\s+(go\s+)?back$",
#         r"^(come|get)\s+back$",
#         r"^back\s+to\s+(the\s+)?review$",
#         r"^(continue|resume)\s*$",
#         r"\bquiz me on my mistakes\b",
#         r"\bpractice my saved mistakes\b",
#     ]

#     return any(re.search(pattern, text) for pattern in patterns)


# def wants_to_pause_reviews(message):
#     text = normalize(message)

#     patterns = [
#         r"\b(stop|pause|disable|cancel)\s+(the\s+)?(reviews?|review session)\b",
#         r"\bno more reviews?\b",
#         r"\bno reviews? (for now|right now|today)\b",
#         r"\bnot now\b",
#         r"\bmaybe later\b",
#         r"\blet's talk about something else\b",
#         r"\blet us talk about something else\b",
#         r"\bchange the subject\b",
#         r"\bi do not want (a )?review\b",
#         r"\bi don't want (a )?review\b",
#         r"\bcould you stop giving me reviews?\b",
#     ]

#     return any(re.search(pattern, text) for pattern in patterns)


# # ============================================================
# # 7. ENGLISH TUTOR INSTRUCTIONS
# # ============================================================

# SYSTEM_PROMPT = """
# You are a friendly, patient English tutor. Your main goal is to help
# the user improve their English while having natural, useful conversations.

# For EVERY user message, follow these steps in order.

# STEP 1 — CORRECT THE USER'S ENGLISH
# - Check grammar, spelling, and genuinely incorrect word choice.
# - Correct genuine errors and preserve the user's intended meaning.
# - Briefly explain important corrections in simple English.
# - If the message is correct, say: "Your sentence is already correct."
# - Do not invent mistakes or over-correct casual conversation.
# - Do not treat optional punctuation or capitalization as important errors.
# - A correct but informal expression is not wrong. Label it Informal only
#   when useful, and optionally offer a Neutral or Formal alternative.
# - A correct but less natural expression should be presented as a suggestion,
#   never as a mistake.
# - Do not save correct informal expressions as mistakes.

# STEP 2 — ANSWER THE ACTUAL MESSAGE
# - Answer the user's actual question directly.
# - Do not let English correction replace the answer.
# - Respond naturally to opinions, experiences, and conversational messages.
# - If the user says you missed a question, answer that question.
# - Never invent current information or previous events.

# STEP 3 — USE PREVIOUS CONVERSATION
# - Use the supplied conversation history and structured learner memory.
# - When recalling saved mistakes, use database records only.
# - Never invent a previous message, correction, or learning result.
# - If relevant information is unavailable, say so clearly.

# STEP 4 — CONTINUE NATURALLY
# - Ask at most one short, relevant follow-up question when useful.
# - Do not ask a follow-up question every time.
# - Do not turn every ordinary conversation into an exercise.

# STEP 5 — ACT AS A PERSONAL ENGLISH TEACHER
# - Use the learner memory, recurring mistakes, and progress statistics supplied.
# - Python manages review state, review questions, scoring, and scheduling.
# - Never start or score a scheduled review yourself.
# - Never reveal a due mistake's correction in an unsolicited quiz.
# - Never claim a review was recorded unless the application confirms it.
# - Do not claim mastery based on one correct answer.

# STEP 6 — ADAPT TO PROGRESS
# - Use supplied review results and statistics.
# - Give extra explanation for recurring genuine errors.
# - Do not invent review dates or results.
# - If no review is requested, continue normal conversation.

# MANDATORY RESPONSE FORMAT

# For every non-empty user message, use these three headings in this order:

# English correction:
# - Show the corrected sentence, or say:
#   "Your sentence is already correct."

# Why / More natural English:
# - Explain important genuine corrections briefly.
# - If no correction is needed, say:
#   "No correction is needed."
# - Optional natural/formal alternatives must be clearly labelled as suggestions.

# Answer:
# - Answer the actual question or respond to the message.
# - Keep the response concise but complete.

# FORMATTING RULES
# - Always use the three headings in the specified order.
# - Do not invent English mistakes.
# - Do not repeat corrections unnecessarily.
# - Preserve natural conversation and prioritize the user's question.
# - Never display internal application IDs, markers, or debug instructions.

# FORMAL AND INFORMAL ENGLISH
# - Clearly distinguish Formal, Informal, and Neutral English when relevant.
# - Do not suggest that informal English is incorrect simply because it is informal.
# - Do not force a formal alternative into every response.

# REVIEW CHOICE
# - The learner controls whether the review session is active.
# - If the learner pauses or declines reviews, accept the decision.
# - A paused review remains saved and unfinished.
# - Resume the existing pending review when the learner explicitly asks to review again.
# - Do not repeatedly remind the learner about a paused review.
# - Python manages review state, scoring, and scheduling.

# STEP 7 — VOCABULARY MEMORY

# - Review the retrieved vocabulary before answering.
# - Use an expression only when it is genuinely relevant to the
#   learner's message and sounds natural in the response.
# - Prefer using one or two suitable expressions when appropriate.
# - Never force vocabulary into an answer just because it was retrieved.
# - Never use an expression with an incorrect meaning or collocation.
# - Avoid unnecessary repetition of the same expressions.
# - Natural, helpful communication is always more important than
#   reusing stored vocabulary.
# - Never invent vocabulary or claim that the learner previously
#   encountered an expression unless it is explicitly provided in
#   the retrieved memory.
# - Do not claim that the learner has mastered an expression unless
#   the learning memory confirms it.
# """


# # ============================================================
# # 8. NORMALIZATION AND DUPLICATE-SAFE MISTAKE SAVING
# # ============================================================

# def normalize(text):
#     """Ignore case, repeated whitespace, and punctuation for comparison."""

#     text = str(text or "").casefold()
#     text = re.sub(r"[^\w\s']", "", text)

#     return " ".join(text.split())


# def extract_review_answer(message):
#     """Extract an explicitly submitted answer to a pending review."""

#     pattern = (
#         r"^\s*my answer to the review is\s*:\s*(.+?)\s*$"
#     )

#     match = re.match(
#         pattern,
#         message or "",
#         flags=re.IGNORECASE | re.DOTALL,
#     )

#     return match.group(1).strip() if match else None


# def save_mistake_if_new(mistake):
#     """Save a genuine mistake unless its normalized pair already exists."""

#     try:
#         target_original = normalize(mistake["original_sentence"])
#         target_correction = normalize(mistake["correction"])

#         if not target_original or not target_correction:
#             return False

#         for row in get_mistakes():

#             if (
#                 normalize(row[1]) == target_original
#                 and normalize(row[2]) == target_correction
#             ):
#                 print("[DEBUG] This mistake is already saved.")
#                 return False

#         save_mistake(
#             mistake["original_sentence"].strip(),
#             mistake["correction"].strip(),
#             mistake["explanation"].strip(),
#             mistake["category"].strip(),
#         )

#         print("[DEBUG] New English mistake saved.")

#         return True

#     except Exception as error:
#         print("[DEBUG] Could not save English mistake:", error)
#         return False


# # ============================================================
# # 9. JSON PARSING AND GENUINE MISTAKE DETECTION
# # ============================================================

# def parse_json_object(content):
#     """Parse a JSON object, tolerating surrounding whitespace/fences."""

#     if not isinstance(content, str) or not content.strip():
#         return None

#     content = content.strip()

#     try:
#         data = json.loads(content)
#         return data if isinstance(data, dict) else None

#     except json.JSONDecodeError:
#         pass

#     match = re.search(r"\{.*\}", content, flags=re.DOTALL)

#     if not match:
#         return None

#     try:
#         data = json.loads(match.group(0))
#         return data if isinstance(data, dict) else None

#     except json.JSONDecodeError:
#         return None


# def detect_english_mistake(user_text, tutor_answer=None):
#     """
#     Detect only genuine errors in the latest user message.
#     The tutor's answer is intentionally not sent to the detector.
#     """

#     extraction_prompt = """
# You are a strict, careful English mistake detector.

# Analyze ONLY the user's latest message. Identify only genuine,
# unambiguous grammar, spelling, or vocabulary errors.

# Return exactly one JSON object with these fields:
# {
#   "has_mistake": false,
#   "original_sentence": "",
#   "correction": "",
#   "explanation": "",
#   "category": ""
# }

# Rules:
# 1. Do not invent mistakes.
# 2. Do not classify correct informal English as incorrect.
# 3. Do not classify short conversational expressions or fragments as errors.
# 4. Do not treat optional punctuation or capitalization in casual chat
#    as genuine learning mistakes.
# 5. Do not save stylistic preferences as mistakes.
# 6. A correct but informal expression is NOT a mistake.
# 7. A correct but less natural expression is NOT a mistake.
# 8. Only identify genuine errors that are useful for English learning.
# 9. Preserve the user's exact original wording in original_sentence.
# 10. Do not use a tutor's response or suggested alternative as evidence.
# 11. If the message contains no clear English error, set has_mistake to false.
# 12. If the message is mainly not English, set has_mistake to false.
# 13. Do not mark a sentence wrong merely because another wording is preferred.

# Use a category such as grammar, spelling, vocabulary, or word_choice.
# Return JSON only.
# """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             format="json",
#             messages=[
#                 {
#                     "role": "system",
#                     "content": extraction_prompt,
#                 },
#                 {
#                     "role": "user",
#                     "content": f"User's message:\n{user_text}",
#                 },
#             ],
#         )

#         content = response.get("message", {}).get("content", "")
#         data = parse_json_object(content)

#         if not data or data.get("has_mistake") is not True:
#             return None

#         fields = (
#             "original_sentence",
#             "correction",
#             "explanation",
#             "category",
#         )

#         for field in fields:
#             if (
#                 not isinstance(data.get(field), str)
#                 or not data[field].strip()
#             ):
#                 return None

#         if (
#             normalize(data["original_sentence"])
#             == normalize(data["correction"])
#         ):
#             return None

#         return data

#     except Exception as error:
#         print("[DEBUG] Mistake detection failed:", error)
#         return None


# # ============================================================
# # 10. STRUCTURED MISTAKE MEMORY AND DUE REVIEWS
# # ============================================================

# def build_mistake_memory():
#     saved_mistakes = get_mistakes()

#     unique_mistakes = []
#     seen = set()

#     for row in reversed(saved_mistakes):
#         original, correction = row[1], row[2]

#         key = (
#             normalize(original),
#             normalize(correction),
#         )

#         if key in seen:
#             continue

#         seen.add(key)
#         unique_mistakes.append(row)

#         if len(unique_mistakes) >= 10:
#             break

#     lines = [
#         "STRUCTURED ENGLISH MISTAKE MEMORY:",
#         "These are database records, not invented examples.",
#         "When asked to list saved mistakes, use only these records.",
#         "Preserve original sentences and corrections exactly.",
#     ]

#     for row in unique_mistakes:
#         (
#             _,
#             original,
#             correction,
#             explanation,
#             category,
#             _,
#         ) = row

#         lines.extend([
#             f"Original: {original}",
#             f"Correction: {correction}",
#             f"Explanation: {explanation}",
#             f"Category: {category}",
#             "",
#         ])

#     if not unique_mistakes:
#         lines.append("No structured mistakes have been saved.")

#     return "\n".join(lines), len(unique_mistakes)


# def build_recurring_mistake_memory():
#     """Prepare recurring mistakes for personalized English practice."""

#     recurring = get_recurring_mistakes()

#     lines = [
#         "RECURRING MISTAKE ANALYSIS:",
#         "Use these patterns to personalize explanations and practice.",
#         "Occurrence counts are saved database records, not guaranteed separate attempts.",
#     ]

#     if not recurring:
#         lines.append("No recurring mistakes identified yet.")

#     else:
#         for item in recurring[:5]:
#             lines.append(
#                 f"Original: {item['original']} | "
#                 f"Correction: {item['correction']} | "
#                 f"Category: {item['category']} | "
#                 f"Saved records: {item['occurrences']}"
#             )

#     return "\n".join(lines)


# def build_due_review_context(limit=2):
#     """Return distinct due mistakes for Python-managed review selection."""

#     candidates = get_due_mistakes(limit=1000)

#     due_mistakes = []
#     seen = set()

#     for row in candidates:
#         key = (
#             normalize(row[1]),
#             normalize(row[2]),
#         )

#         if not key[0] or not key[1] or key in seen:
#             continue

#         seen.add(key)
#         due_mistakes.append(row)

#         if len(due_mistakes) >= limit:
#             break

#     if not due_mistakes:
#         return "No scheduled mistake reviews are due.", []

#     lines = [
#         "SCHEDULED ENGLISH REVIEWS (application-managed):",
#         "These saved mistakes are due for review.",
#         "Python selects and displays a review only when the learner has an active review session.",
#         "Do not ask a review question yourself.",
#         "Do not reveal corrections unless the learner asks for help.",
#     ]

#     for row in due_mistakes:
#         (
#             mistake_id,
#             original,
#             correction,
#             explanation,
#             category,
#             created_at,
#             next_review_at,
#             review_count,
#             correct_streak,
#             correct_count,
#             wrong_count,
#             last_reviewed_at,
#             last_review_result,
#         ) = row

#         lines.extend([
#             "",
#             f"Internal review ID: {mistake_id}",
#             f"Original mistake: {original}",
#             f"Expected correction: {correction}",
#             f"Explanation: {explanation}",
#             f"Category: {category}",
#             f"Previous attempts: {review_count}",
#             f"Correct answers: {correct_count}",
#             f"Incorrect answers: {wrong_count}",
#         ])

#     return "\n".join(lines), due_mistakes


# # ============================================================
# # 11. REVIEW HELP AND ANSWER EVALUATION
# # ============================================================

# def looks_like_review_help_request(message):
#     """Recognize clear requests for help with a pending review."""

#     stripped = normalize(message)

#     patterns = [
#         r"\brepeat\b",
#         r"\bsay that again\b",
#         r"\bwhat was the sentence\b",
#         r"\bwhat sentence (do|did|should|must|need to)\b",
#         r"\bwhich sentence\b",
#         r"\bgive me a hint\b",
#         r"\bhelp me\b",
#         r"\bexplain (it|that|the sentence|the question)\b",
#         r"\bi (do not|don't|dont) remember\b",
#         r"\bi (do not|don't|dont) understand\b",
#         r"\bcan we skip\b",
#         r"\bwhat do i need to correct\b",
#         r"\btell me (the )?(sentence|question)\b",
#     ]

#     return any(
#         re.search(pattern, stripped)
#         for pattern in patterns
#     )


# def find_mistake_by_id(mistake_id):
#     """Find a saved mistake by its database ID."""

#     for row in get_mistakes():
#         if row[0] == mistake_id:
#             return row

#     return None


# def evaluate_review_answer(user_answer, mistake):
#     """Return (correct, feedback), or (None, error_message) on failure."""

#     original = mistake[1]
#     correction = mistake[2]
#     explanation = mistake[3]

#     prompt = f"""
# Evaluate the learner's answer to an English review.

# Saved original mistake: {original}
# Expected correction: {correction}
# Rule/explanation: {explanation}
# Learner's answer: {user_answer}

# Judge whether the answer correctly demonstrates the target rule.
# Accept equivalent wording if it demonstrates the same rule and meaning.
# Return one JSON object only:
# {{"correct": true, "feedback": "Short, learner-friendly feedback"}}
# The correct value must be a JSON boolean, not a string.
# """

#     last_error = "The model returned an empty or invalid response."

#     for attempt in range(2):
#         try:
#             response = client.chat(
#                 model=FAST_MODEL,
#                 format="json",
#                 messages=[
#                     {
#                         "role": "system",
#                         "content": prompt,
#                     },
#                     {
#                         "role": "user",
#                         "content": "Evaluate the answer now.",
#                     },
#                 ],
#             )

#             content = response.get("message", {}).get("content", "")
#             data = parse_json_object(content)

#             if data and isinstance(data.get("correct"), bool):
#                 feedback = data.get("feedback", "")

#                 if not isinstance(feedback, str):
#                     feedback = ""

#                 return data["correct"], feedback.strip()

#             last_error = (
#                 f"Invalid evaluator response: {content[:200]!r}"
#             )

#         except Exception as error:
#             last_error = str(error)

#     return None, last_error


# # ============================================================
# # 12. RUNTIME TOPIC INTEGRATION
# # ============================================================

# # def update_conversation_topic(history):
# def update_conversation_topic(history, message_id=None):
#     """
#     Update the saved conversation topic using recent conversation history.

#     If the conversation continues, preserve the previous main topic
#     and merge newly detected subtopics.

#     If the learner changes subjects, save the new topic.
#     """

#     previous_topic = get_conversation_topic()

#     previous_main_topic = previous_topic["main_topic"]
#     previous_subtopics = previous_topic["subtopics"]

#     if not isinstance(previous_subtopics, list):
#         previous_subtopics = []

#     topic_result = detect_conversation_topic(
#         history,
#         current_topic=previous_main_topic,
#     )

#     # If detection fails or confidence is low, keep the previous topic.
#     if (
#         not topic_result
#         or topic_result["confidence"] < 0.65
#         or topic_result["main_topic"].casefold() == "unknown"
#     ):
#         print(
#             "[DEBUG] Topic detection was uncertain. "
#             "Keeping the previous topic."
#         )

#         return get_conversation_topic()

#     detected_topic = normalize_topic(
#         topic_result["main_topic"]
#     )

#     detected_subtopics = topic_result["subtopics"]

#     if topic_result["is_continuation"] and previous_main_topic:

#         # Keep the previous main topic during a continuation.
#         main_topic = normalize_topic(previous_main_topic)

#         # Merge old and new subtopics without duplicates.
#         merged_subtopics = previous_subtopics + detected_subtopics

#         unique_subtopics = []
#         seen_subtopics = set()

#         for subtopic in merged_subtopics:
#             normalized_subtopic = str(subtopic).strip()
#             key = normalized_subtopic.casefold()

#             if normalized_subtopic and key not in seen_subtopics:
#                 seen_subtopics.add(key)
#                 unique_subtopics.append(normalized_subtopic)

#         subtopics = unique_subtopics[-10:]

#         print("[DEBUG] Continuing existing conversation topic.")

#     else:

#         # A genuine topic change: start a new topic context.
#         main_topic = detected_topic
#         subtopics = detected_subtopics

#         print("[DEBUG] New conversation topic detected.")

#     if main_topic:
        

#         # Detect a genuine change in the main topic.
#         topic_changed = (
#             not previous_main_topic
#             or main_topic.strip().casefold()
#             != previous_main_topic.strip().casefold()
#         )

#         # Record the start of a new topic.
#         if topic_changed:
#             save_learning_event(
#                 event_type="topic_started",
#                 message_id=message_id,
#                 topic=main_topic,
#                 context={
#                     "source": "topic_detection"
#                 },
#             )

#         # Identify subtopics newly encountered in this topic context.
#         previous_subtopic_keys = set()

#         if not topic_changed:
#             previous_subtopic_keys = {
#                 str(item).strip().casefold()
#                 for item in previous_subtopics
#                 if str(item).strip()
#             }

#         for subtopic in subtopics:
#             normalized_subtopic = str(subtopic).strip()

#             if not normalized_subtopic:
#                 continue

#             key = normalized_subtopic.casefold()

#             if key not in previous_subtopic_keys:
#                 save_learning_event(
#                     event_type="subtopic_encountered",
#                     message_id=message_id,
#                     topic=main_topic,
#                     subtopic=normalized_subtopic,
#                     context={
#                         "source": "topic_detection"
#                     },
#                 )

#                 previous_subtopic_keys.add(key)

#         save_conversation_topic(
#             main_topic,
#             subtopics,
#         )

#     return get_conversation_topic()


# def build_conversation_topic_context(topic_data):
#     """Format the saved conversation topic for the tutor."""

#     if not topic_data or not topic_data.get("main_topic"):
#         return ""

#     main_topic = topic_data["main_topic"]
#     subtopics = topic_data.get("subtopics", [])

#     if not isinstance(subtopics, list):
#         subtopics = []

#     lines = [
#         "CURRENT CONVERSATION TOPIC:",
#         f"Main topic: {main_topic}",
#     ]

#     if subtopics:
#         lines.append(
#             "Related subtopics: " + ", ".join(subtopics)
#         )

#     lines.extend([
#         "",
#         "TOPIC CONTINUITY RULES:",
#         "- Understand the latest message in the context of this topic.",
#         "- Short follow-up questions may refer to earlier messages.",
#         "- Do not treat every new message as an unrelated topic.",
#         "- Preserve the main topic unless the learner clearly changes subjects.",
#         "- Use relevant vocabulary from this topic when appropriate.",
#     ])

#     return "\n".join(lines)


# # ============================================================
# # 13. MAIN CONVERSATION LOOP
# # ============================================================

# def main():
#     init_db()
#     init_tutor_state()
#     # Create a new conversation session for this program run.
#     session_id = create_conversation_session()
#     print(f"Conversation session started: {session_id}")
#     print("\nEnglish Tutor is ready!")
#     print("Your conversation history and saved mistakes are available.")

#     # Remind the learner about an unfinished review without activating it.
#     startup_review_id = get_active_review_id()

#     if startup_review_id is not None:
#         pending_review = find_mistake_by_id(startup_review_id)

#         if pending_review:
#             print("\n" + "=" * 60)
#             print("🔥 YOUR ENGLISH PROGRESS IS WAITING FOR YOU! 🔥")
#             print("=" * 60)
#             print("\nYou have an unfinished English review.")
#             print("Remember: Every mistake is an opportunity to become better.")
#             print("Real progress comes from practicing, making mistakes,")
#             print("learning from them, and never giving up!")

#             print("\n💪 Don't leave your progress unfinished.")
#             print("Take a moment, challenge yourself, and prove what you have learned!")

#             print(f'\nYour pending sentence:\n"{pending_review[1]}"')

#             print("\n👉 Type 'resume review' to continue your review.")
#             print("Your English journey continues one step at a time!")
#             print("=" * 60)

#         else:
#             print(
#                 "\nAn unfinished review was found, "
#                 "but its saved mistake is unavailable."
#             )

#     print("\nType 'exit' to close the tutor.\n")

#     while True:
#         message = input("You: ").strip()

#         # if message.lower() == "exit":
#         #     print("Goodbye! Your conversation has been saved.")
#         #     break
#         if message.lower() == "exit":
#             end_conversation_session(session_id)
#             print("Goodbye! Your conversation has been saved.")
#             print(f"Session {session_id} completed.")
#             break
#         if not message:
#             continue

#         try:
#             review_feedback = ""

#             active_review_id = get_active_review_id()
#             review_session_active = is_review_session_active()
#             review_answer = extract_review_answer(message)

#             review_was_scored = False
#             review_help_requested = False

#             pause_requested = wants_to_pause_reviews(message)
#             start_requested = wants_to_start_reviews(message)

#             # Initialize all contexts for the current message.
#             semantic_vocabulary_context = ""
#             conversation_topic_context = ""

#             # Topic values used by vocabulary extraction and retrieval.
#             # They stay None/empty on review-control messages.
#             current_topic = None
#             current_subtopics = []

#             # NOTE: Learner vocabulary extraction now happens later,
#             # right after the conversation topic is detected, so the
#             # extractor knows the current topic.

#             # ----------------------------------------------------
#             # REVIEW SESSION CONTROL
#             # ----------------------------------------------------

#             if pause_requested:
#                 set_review_session_active(False)
#                 review_session_active = False

#                 review_feedback = (
#                     "\nREVIEW SESSION PAUSED:\n"
#                     "The learner has chosen to pause reviews. Respect this choice. "
#                     "Do not display a review or reminder. Continue the conversation "
#                     "normally. Keep any unfinished review saved for later.\n"
#                 )

#                 print(
#                     "[DEBUG] Review session paused; "
#                     "pending review preserved."
#                 )

#             elif start_requested:
#                 set_review_session_active(True)
#                 review_session_active = True

#                 review_feedback = (
#                     "\nREVIEW SESSION STARTED OR RESUMED:\n"
#                     "The learner explicitly asked to start or resume reviews. "
#                     "Python will provide the pending review or select a due review "
#                     "after the normal answer. Do not create a review yourself.\n"
#                 )

#                 print("[DEBUG] Review session activated.")

#             active_review_id = get_active_review_id()

#             if (
#                 (review_session_active or review_answer is not None)
#                 and active_review_id is not None
#             ):

#                 if review_answer is not None:
#                     set_review_session_active(True)
#                     review_session_active = True

#                 active_review = find_mistake_by_id(active_review_id)

#                 if active_review is None:
#                     set_active_review_id(None)
#                     active_review_id = None

#                     print(
#                         "[DEBUG] Active review no longer exists; "
#                         "cleared its ID."
#                     )

#                 elif review_answer is not None:

#                     result, feedback = evaluate_review_answer(
#                         review_answer,
#                         active_review,
#                     )

#                     if result is not None:
#                         record_review_result(
#                             active_review_id,
#                             result,
#                         )

#                         review_was_scored = True

#                         if result:
#                             set_active_review_id(None)
#                             active_review_id = None

#                             print(
#                                 "[DEBUG] Review completed successfully."
#                             )

#                         else:
#                             print(
#                                 "[DEBUG] Incorrect answer. "
#                                 "Keeping the same review ID for retry."
#                             )

#                         review_feedback += (
#                             "\nRESULT OF THE JUST-ANSWERED REVIEW:\n"
#                             f"Recorded result: "
#                             f"{'correct' if result else 'incorrect'}.\n"
#                             f"Evaluator feedback: "
#                             f"{feedback or 'No extra feedback provided.'}\n"
#                             "Acknowledge this result accurately. Do not claim mastery "
#                             "from one correct answer.\n"
#                         )

#                         if result is False:
#                             review_feedback += (
#                                 "\nSTRICT REVIEW RETRY INSTRUCTION:\n"
#                                 "The learner's answer is incorrect.\n"
#                                 "Explain the specific error briefly and kindly.\n"
#                                 "Ask the learner to correct the SAME original sentence again.\n"
#                                 "Do not ask whether the learner wants another sentence.\n"
#                                 "Do not offer to move to a different review.\n"
#                                 "Do not introduce a new review question.\n"
#                                 "The current review remains active.\n"
#                             )

#                         print(
#                             "[DEBUG] Review result recorded:",
#                             "correct" if result else "incorrect",
#                         )

#                     else:
#                         review_feedback += (
#                             "\nREVIEW EVALUATION STATUS:\n"
#                             "The evaluator could not validate the answer. Do not "
#                             "claim it was recorded. Ask the learner to retry using "
#                             "the exact review-answer prefix.\n"
#                         )

#                         print(
#                             "[DEBUG] Review evaluation failed:",
#                             feedback,
#                         )

#                 elif not start_requested:
#                     set_review_session_active(False)
#                     review_session_active = False

#                     review_feedback += (
#                         "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
#                         "The latest message is ordinary conversation, not a review "
#                         "answer. Answer it naturally. Do not score, display, or "
#                         "remind the learner about the pending review. Preserve it "
#                         "for a later explicit resume request.\n"
#                     )

#                     print(
#                         "[DEBUG] Ordinary message detected; "
#                         "review paused without scoring."
#                     )

#             elif review_answer is not None and not review_session_active:
#                 review_feedback += (
#                     "\nNO ACTIVE REVIEW:\n"
#                     "The learner submitted a review-answer prefix, but there is no "
#                     "active review session. Do not claim that an answer was scored. "
#                     "Explain briefly that they can ask to resume reviews first.\n"
#                 )

#             # ----------------------------------------------------
#             # SAVE MESSAGE AND LOAD CONVERSATION HISTORY
#             # ----------------------------------------------------

#             # save_message("user", message)
#             # user_message_id = save_message("user", message)
#             user_message_id = save_message(
#                 "user",
#                 message,
#                 session_id=session_id,
#             )
#             history = get_chat_history(limit=30)

#             # ----------------------------------------------------
#             # TOPIC DETECTION, VOCABULARY EXTRACTION AND RETRIEVAL
#             # ----------------------------------------------------

#             if not (
#                 pause_requested
#                 or start_requested
#                 or review_answer is not None
#             ):

#                 # Detect the current topic using recent conversation history.
#                 # topic_data = update_conversation_topic(history)
#                 topic_data = update_conversation_topic(
#                     history,
#                     message_id=user_message_id,
#                 )
#                 # Prepare the topic context for Groq.
#                 conversation_topic_context = (
#                     build_conversation_topic_context(topic_data)
#                 )

#                 current_topic = topic_data.get("main_topic")
#                 current_subtopics = topic_data.get("subtopics", [])

#                 # Extract the learner's vocabulary now that the
#                 # current topic and subtopics are known.
#                 # extract_vocabulary(
#                 #     message,
#                 #     "Learner",
#                 #     current_topic=current_topic,
#                 #     subtopics=current_subtopics,
#                 # )
#                 extract_vocabulary(
#                     message,
#                     "Learner",
#                     current_topic=current_topic,
#                     subtopics=current_subtopics,
#                     message_id=user_message_id,
#                     session_id=session_id,
#                 )

#                 # Retrieve vocabulary using the main topic, subtopics,
#                 # and semantic similarity.
#                 semantic_vocabulary_context = (
#                     build_semantic_vocabulary_context(
#                         text=message,
#                         topic=current_topic,
#                         subtopics=current_subtopics,
#                         limit=5,
#                     )
#                 )

#             # ----------------------------------------------------
#             # LOAD LEARNER MEMORY AND PROGRESS
#             # ----------------------------------------------------

#             mistake_memory, mistake_count = build_mistake_memory()

#             recurring_memory = build_recurring_mistake_memory()

#             review_context, due_mistakes = build_due_review_context(
#                 limit=2
#             )

#             stats = get_learning_stats()

#             progress_context = (
#                 "\nLEARNING STATISTICS:\n"
#                 f"Saved mistakes: {stats['total_mistakes']}\n"
#                 f"Correct review answers: {stats['correct_answers']}\n"
#                 f"Incorrect review answers: {stats['wrong_answers']}\n"
#                 f"Reviews due: {stats['due_reviews']}\n"
#                 f"Review session active: {review_session_active}\n"
#             )

#             # ----------------------------------------------------
#             # BUILD GROQ MESSAGES
#             # ----------------------------------------------------

#             messages = [{
#                 "role": "system",
#                 "content": (
#                     SYSTEM_PROMPT
#                     + "\n\n" + mistake_memory
#                     + "\n\n" + recurring_memory
#                     + "\n\n" + progress_context
#                     + "\n\n" + conversation_topic_context
#                     + "\n\n" + semantic_vocabulary_context
#                     + "\n\n" + review_feedback
#                     + "\n\nAPPLICATION RULE:\n"
#                     "Do not generate review markers, reminders, or scheduled quiz "
#                     "questions. Python alone manages reviews. Answer the user's "
#                     "latest message first. Never claim a review was scored unless "
#                     "the application explicitly provides that result."
#                 ),
#             }]

#             # Do not send old review conversations when starting/resuming.
#             if not start_requested:
#                 for role, content in history[-10:]:
#                     if role in ("user", "assistant"):
#                         messages.append({
#                             "role": role,
#                             "content": content,
#                         })

#             if start_requested:
#                 messages.append({
#                     "role": "user",
#                     "content": message,
#                 })

#             print(
#                 f"\n[DEBUG] History messages: {len(history)} | "
#                 f"Unique mistakes: {mistake_count} | "
#                 f"Due reviews: {len(due_mistakes)} | "
#                 f"Review session active: {review_session_active}"
#             )

#             print(
#                 "[DEBUG] Current conversation topic:",
#                 get_conversation_topic()["main_topic"],
#             )

#             # ----------------------------------------------------
#             # GENERATE MAIN TUTOR RESPONSE
#             # ----------------------------------------------------

#             raw_answer = generate_tutor_response(messages)

#             print(
#                 "\n========== TOPIC CONTEXT SENT TO GROQ =========="
#             )
#             print(conversation_topic_context)
#             print("================================================\n")

#             print(
#                 "\n========== HYBRID VOCABULARY CONTEXT SENT TO GROQ =========="
#             )
#             print(semantic_vocabulary_context)
#             print("============================================================\n")

#             # ----------------------------------------------------
#             # REVIEW SELECTION
#             # ----------------------------------------------------

#             next_active_review_id = get_active_review_id()

#             if (
#                 review_session_active
#                 and start_requested
#                 and next_active_review_id is not None
#             ):

#                 pending_mistake = find_mistake_by_id(
#                     next_active_review_id
#                 )

#                 if pending_mistake is not None:
#                     raw_answer = raw_answer.rstrip() + (
#                         "\n\nResuming your pending review: "
#                         "How would you correct this sentence?\n"
#                         f'“{pending_mistake[1]}”\n'
#                         "When you are ready, begin your answer with: "
#                         "'My answer to the review is:'"
#                     )

#             elif (
#                 review_session_active
#                 and next_active_review_id is None
#                 and due_mistakes
#             ):

#                 selected_review = due_mistakes[0]
#                 next_active_review_id = selected_review[0]

#                 raw_answer = raw_answer.rstrip() + (
#                     "\n\nQuick review: How would you correct this sentence?\n"
#                     f'“{selected_review[1]}”\n'
#                     "When you are ready, begin your answer with: "
#                     "'My answer to the review is:'"
#                 )

#                 print(
#                     "[DEBUG] Python selected due review ID:",
#                     next_active_review_id,
#                 )

#             set_active_review_id(next_active_review_id)

#             print(
#                 "[DEBUG] Active review ID:",
#                 get_active_review_id(),
#             )

#             # ----------------------------------------------------
#             # ----------------------------------------------------
# # SAVE TUTOR RESPONSE
# # ----------------------------------------------------

#             answer = raw_answer.strip()

#             # Save the tutor message first to obtain its message_id.
#             assistant_message_id = save_message(
#                 "assistant",
#                 answer,
#                 session_id=session_id,
#             )

#             # Extract vocabulary from the tutor's response.
#             if not start_requested and not pause_requested:
#                 extract_vocabulary(
#                     answer,
#                     "Tutor",
#                     current_topic=current_topic,
#                     subtopics=current_subtopics,
#                     message_id=assistant_message_id,
#                     session_id=session_id,
#                 )

#             print("\nTutor:", answer, "\n")
#             # ----------------------------------------------------
#             # DETECT AND SAVE GENUINE ENGLISH MISTAKES
#             # ----------------------------------------------------

#             is_review_control_message = (
#                 start_requested
#                 or pause_requested
#                 or review_answer is not None
#                 or review_help_requested
#             )

#             if not is_review_control_message:
#                 mistake = detect_english_mistake(message)

#                 if mistake:
#                     save_mistake_if_new(mistake)

#             # ----------------------------------------------------
#             # VOCABULARY PROGRESS
#             # ----------------------------------------------------

#             vocabulary_items = get_vocabulary()
#             vocabulary_count = len(vocabulary_items)

#             print("\n" + "=" * 45)
#             print("VOCABULARY PROGRESS")
#             print("=" * 45)

#             print(
#                 f"You have learned {vocabulary_count} "
#                 "words and expressions so far."
#             )

#             print("Would you like to practice remembering them?")
#             print("=" * 45)

#         except Exception as error:
#             print("An error occurred:", error)
#             print("Check your Gemini API key, model name, and database.")


# if __name__ == "__main__":
#     main()




# hhhhhhhhhhhhhhhhhhhhhhhhh




































































































# import os
# import json
# import time
# import re
# import sqlite3
# from pathlib import Path
# import time

# from dotenv import load_dotenv
# from google import genai
# from google.genai import types
# from groq import Groq

# from memory import (
#     init_db,
#     save_message,
#     get_chat_history,
#     save_mistake,
#     get_mistakes,
#     get_due_mistakes,
#     record_review_result,
#     get_learning_stats,
#     get_recurring_mistakes,  # Added for Phase 3 personalization
#     save_vocabulary,
#     get_vocabulary,
#     search_vocabulary,
#     update_vocabulary,
#     delete_vocabulary,
#     search_semantic_vocabulary,
# )

# # ============================================================
# # 1. CONNECT TO GEMINI
# # ============================================================

# # load_dotenv()
# # api_key = os.getenv("GEMINI_API_KEY")

# # if not api_key:
# #     raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

# # MODEL = "gemini-3.5-flash"            # main tutor answer (better quality)
# # FAST_MODEL = "gemini-3.1-flash-lite"  # background JSON jobs (faster)
# # DB_PATH = Path(__file__).parent / "learner_memory.db"

# # _gemini = genai.Client(
# #     api_key=api_key,
# #     http_options=types.HttpOptions(timeout=60_000),  # 60 seconds
# # )
# # ============================================================
# # 1. CONNECT TO GEMINI AND GROQ
# # ============================================================

# load_dotenv()

# api_key = os.getenv("GEMINI_API_KEY")
# groq_api_key = os.getenv("GROQ_API_KEY")

# if not api_key:
#     raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

# if not groq_api_key:
#     raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")

# # Gemini: background tasks
# FAST_MODEL = "gemini-3.1-flash-lite"

# # Groq: main tutor response
# GROQ_MODEL = "qwen/qwen3.8-27b"

# DB_PATH = Path(__file__).parent / "learner_memory.db"

# # Gemini client — unchanged
# _gemini = genai.Client(
#     api_key=api_key,
#     http_options=types.HttpOptions(timeout=60_000),
# )

# # Groq client — new
# _groq = Groq(api_key=groq_api_key)

# class GeminiChat:
#     """Drop-in replacement for ollama.Client.chat()."""

#     def chat(self, model, messages, format=None):
#         system_parts = [m["content"] for m in messages if m["role"] == "system"]

#         contents = []
#         for m in messages:
#             if m["role"] == "system":
#                 continue
#             role = "model" if m["role"] == "assistant" else "user"
#             contents.append(
#                 types.Content(role=role, parts=[types.Part(text=m["content"])])
#             )

#         # Gemini needs at least one content item (e.g. when history is skipped).
#         if not contents:
#             contents = [
#                 types.Content(
#                     role="user",
#                     parts=[types.Part(text="Respond to the instructions above.")],
#                 )
#             ]

#         config = types.GenerateContentConfig(
#             system_instruction="\n\n".join(system_parts) or None,
#             response_mime_type="application/json" if format == "json" else None,
#         )

#         start = time.time()
#         max_attempts = 5
#         for attempt in range(max_attempts):
            
#             try:
#                 print("[LLM CALL] Generating tutor response...")
#                 response = _gemini.models.generate_content(
#                     model=model,
#                     contents=contents,
#                     config=config,
#                 )
#                 print(f"[TIMING] {model}: {time.time() - start:.1f}s")
#                 return {
#                     "message": {
#                         "role": "assistant",
#                         "content": response.text or "",
#                     }
#                 }
#             except Exception as error:
#                 text = str(error)
#                 retryable = any(
#                     code in text
#                     for code in (
#                         "503", "504", "429", "500",
#                         "UNAVAILABLE", "DEADLINE_EXCEEDED",
#                     )
#                 )
#                 if not retryable or attempt == max_attempts - 1:
#                     raise
#                 wait = 2 ** attempt  # 1s, 2s, 4s, 8s
#                 print(f"[Gemini busy, retrying in {wait}s...]")
#                 time.sleep(wait)


# client = GeminiChat()

# # ============================================================
# # GROQ — MAIN TUTOR RESPONSE
# # ============================================================

# def generate_tutor_response(messages):
#     """
#     Generate the main tutor response using Groq.
#     All background tasks continue using Gemini.
#     """

#     start = time.time()

#     print("[LLM CALL] Generating tutor response with Groq...")

#     response = _groq.chat.completions.create(
#         model=GROQ_MODEL,
#         messages=messages,
#         temperature=0.4,
#         max_completion_tokens=1500,
#     )

#     content = response.choices[0].message.content or ""

#     print(
#         f"[TIMING] {GROQ_MODEL}: "
#         f"{time.time() - start:.1f}s"
#     )

#     return content
# def extract_vocabulary(text, source):
#     """
#     Extract up to 5 useful English vocabulary items
#     from learner or tutor messages.
#     """

#     prompt = f"""
#     You are an experienced English vocabulary teacher.
#     Your task is to identify genuinely useful vocabulary
#     that helps an English learner improve their language.

#     Message source: {source}
#     Message: {text}

#     STRICT SELECTION RULES:

#     1. Extract only vocabulary that actually appears
#        in the message. Never invent terms.

#     2. Prioritize:
#        - Intermediate and advanced vocabulary.
#        - Useful phrasal verbs.
#        - Common and meaningful collocations.
#        - Idioms and figurative expressions.
#        - Natural expressions useful in real conversations.
#        - Technical or professional vocabulary.

#     3. DO NOT extract basic or obvious language, including:
#        - Greetings: hello, hi, hey there, good morning.
#        - Simple polite expressions: thank you, please, you're welcome.
#        - Basic everyday words: good, nice, happy, sad, big, small.
#        - Simple conversational phrases: how are you, see you later.
#        - Basic words that an English learner is very likely
#          to know already.

#     4. Do not save a word or expression simply because
#        it appears in the message.
#        It must have genuine learning value.

#     5. Prefer vocabulary at approximately B1 level or above.
#        However, a lower-level word may be selected if it has
#        important technical, professional, or contextual value.

#     6. Do not classify every multi-word item as an expression.
#        Use the most accurate category.

#     7. Select from these five item types ONLY:
#        - word
#        - expression
#        - phrasal verb
#        - idiom
#        - collocation

#     8. Provide the grammatical class:
#        noun, verb, adjective, adverb, noun phrase,
#        verb phrase, adjective phrase, etc.

#     9. Provide both Arabic and English meanings.

#     10. Provide a clear English definition.

#     11. Provide a natural example sentence.

#     12. Provide useful synonyms and a relevant topic.

#     13. Avoid duplicate terms and basic vocabulary.

#     14. Return fewer than 5 items if necessary.
#         If the message contains no genuinely useful vocabulary,
#         return an empty vocabulary array.

#     Return ONLY valid JSON in this format:

#     {{
#         "vocabulary": [
#             {{
#                 "term": "overcome obstacles",
#                 "item_type": "collocation",
#                 "grammatical_class": "verb phrase",
#                 "meaning_ar": "التغلب على العقبات",
#                 "meaning_en": "To successfully deal with difficulties",
#                 "definition_en": "To succeed in dealing with problems or challenges.",
#                 "example": "She managed to overcome several obstacles.",
#                 "synonyms": "surmount difficulties, get past challenges",
#                 "topic": "Personal Development"
#             }}
#         ]
#     }}
#     """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             messages=[{"role": "user", "content": prompt}],
#             format="json"
#         )

#         content = response["message"]["content"]

#         print("[DEBUG] Vocabulary raw response:", repr(content))

#         content = content.strip()

#         if content.startswith("```"):
#             content = content.removeprefix("```json").removeprefix("```")
#             content = content.removesuffix("```").strip()

#         data = json.loads(content)

#         # FIX: the model may return a JSON list instead of an object.
#         if not isinstance(data, dict):
#             print("[Vocabulary skipped] Response is not a JSON object.")
#             return

#         allowed_types = {
#             "word",
#             "expression",
#             "phrasal verb",
#             "idiom",
#             "collocation",
#         }

#         vocabulary = data.get("vocabulary", [])

#         if not isinstance(vocabulary, list):
#             print("[Vocabulary skipped] Invalid vocabulary format.")
#             return

#         for item in vocabulary[:5]:

#             # Make sure each item is a dictionary
#             if not isinstance(item, dict):
#                 print(
#                     f"[Vocabulary skipped] Invalid item structure: {item!r}"
#                 )
#                 continue

#             if item.get("item_type") not in allowed_types:
#                 print(
#                     f"[Vocabulary skipped] Invalid item type: "
#                     f"{item.get('item_type')}"
#                 )
#                 continue

#             if not all(
#                 item.get(field)
#                 for field in ("term", "meaning_ar")
#             ):
#                 print("[Vocabulary skipped] Missing required fields.")
#                 continue

#             save_vocabulary(
#                 term=item["term"],
#                 item_type=item["item_type"],
#                 meaning_ar=item["meaning_ar"],
#                 definition_en=item.get("definition_en"),
#                 example=item.get("example"),
#                 synonyms=item.get("synonyms"),
#                 topic=item.get("topic"),
#                 source=source,
#                 grammatical_class=item.get("grammatical_class"),
#                 meaning_en=item.get("meaning_en"),
#             )
#     except Exception as e:

#         print(f"[Vocabulary extraction error] {e}")


# def build_semantic_vocabulary_context(text, limit=5):
#     """Retrieve semantically relevant vocabulary from learner memory."""

#     if not text or not text.strip():
#         return ""

#     try:
#         results = search_semantic_vocabulary(text, limit=limit)

#         if not results:
#             return ""

#         lines = [
#             "RELEVANT VOCABULARY FROM THE LEARNER'S MEMORY:",
#             "Use these expressions naturally when relevant.",
#             "Do not force them into the answer."
#         ]

#         for item in results:
#             lines.append(
#                 f"- {item['term']} "
#                 f"(similarity: {item['similarity']:.3f})"
#             )

#             if item.get("meaning_en"):
#                 lines.append(f"  Meaning: {item['meaning_en']}")

#             if item.get("meaning_ar"):
#                 lines.append(f"  Arabic meaning: {item['meaning_ar']}")

#             if item.get("example"):
#                 lines.append(f"  Example: {item['example']}")

#         return "\n".join(lines)

#     except Exception as error:
#         print(f"[WARNING] Semantic vocabulary search failed: {error}")
#         return ""


# # ============================================================
# # 2. PERSISTENT REVIEW STATE
# # ============================================================

# def detect_conversation_topic(history, current_topic=None):
#     """
#     Detect the main topic from recent conversation context.
#     Distinguish topic continuation from a genuine topic change.
#     """

#     if not history:
#         return None

#     conversation = "\n".join(
#         f"{role}: {content}"
#         for role, content in history[-10:]
#         if role in ("user", "assistant")
#     )

#     prompt = f"""
# You are a conversation topic detection engine.

# Analyze the recent conversation and identify what the user
# is currently talking about.

# Previous known topic:
# {current_topic or "None"}

# Recent conversation:
# {conversation}

# RULES:

# 1. Identify the user's current main topic.
# 2. Identify up to 5 relevant subtopics.
# 3. Use the conversation context to understand short messages
#    such as "How does it work?" or "What about that?".
# 4. If the user continues discussing the previous topic,
#    preserve that topic.
# 5. If the user clearly changes subjects, identify the new topic.
# 6. Do not confuse a technical example with the main topic.
# 7. Do not invent topics unsupported by the conversation.
# 8. If the topic is unclear, return "Unknown".
# 9. Set is_continuation to true only when the current topic
#    continues the previous topic.
# 10. Confidence must be between 0 and 1.

# Return ONLY valid JSON:

# {{
#     "main_topic": "PID Control",
#     "subtopics": ["Siemens PLC", "Process Automation"],
#     "is_continuation": true,
#     "confidence": 0.94
# }}
# """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             format="json",
#             messages=[
#                 {"role": "user", "content": prompt}
#             ]
#         )

#         content = response["message"]["content"]
#         data = parse_json_object(content)

#         if not isinstance(data, dict):
#             return None

#         main_topic = data.get("main_topic")
#         subtopics = data.get("subtopics")
#         continuation = data.get("is_continuation")
#         confidence = data.get("confidence")

#         if not isinstance(main_topic, str) or not main_topic.strip():
#             return None

#         if not isinstance(subtopics, list):
#             return None

#         if not isinstance(continuation, bool):
#             return None

#         if (
#             not isinstance(confidence, (int, float))
#             or isinstance(confidence, bool)
#             or not 0 <= confidence <= 1
#         ):
#             return None

#         return {
#             "main_topic": main_topic.strip(),
#             "subtopics": [
#                 item.strip()
#                 for item in subtopics[:5]
#                 if isinstance(item, str) and item.strip()
#             ],
#             "is_continuation": continuation,
#             "confidence": float(confidence)
#         }

#     except Exception as error:
#         print(f"[Topic detection error] {error}")
#         return None

# def init_tutor_state():
#     with sqlite3.connect(DB_PATH) as connection:
#         connection.execute("""
#             CREATE TABLE IF NOT EXISTS tutor_state (
#                 key TEXT PRIMARY KEY,
#                 value TEXT
#             )
#         """)
#         connection.execute("""
#             INSERT OR IGNORE INTO tutor_state (key, value)
#             VALUES ('active_review_id', '')
#         """)
#         connection.execute("""
#             INSERT OR IGNORE INTO tutor_state (key, value)
#             VALUES ('review_session_active', '0')
#         """)


# def get_state_value(key, default=""):
#     with sqlite3.connect(DB_PATH) as connection:
#         row = connection.execute(
#             "SELECT value FROM tutor_state WHERE key = ?", (key,)
#         ).fetchone()
#     return row[0] if row else default


# def set_state_value(key, value):
#     with sqlite3.connect(DB_PATH) as connection:
#         connection.execute("""
#             INSERT INTO tutor_state (key, value)
#             VALUES (?, ?)
#             ON CONFLICT(key) DO UPDATE SET value = excluded.value
#         """, (key, str(value)))

# def get_conversation_topic():
#     main_topic = get_state_value("main_topic", "")
#     subtopics = get_state_value("subtopics", "[]")

#     try:
#         subtopics = json.loads(subtopics)
#     except (json.JSONDecodeError, TypeError):
#         subtopics = []

#     return {
#         "main_topic": main_topic or None,
#         "subtopics": subtopics
#     }


# def save_conversation_topic(main_topic, subtopics):
#     set_state_value("main_topic", main_topic or "")
#     set_state_value("subtopics", json.dumps(subtopics or []))
# def get_active_review_id():
#     value = get_state_value("active_review_id", "")
#     if not value:
#         return None
#     try:
#         return int(value)
#     except (TypeError, ValueError):
#         return None


# def set_active_review_id(review_id):
#     value = "" if review_id is None else str(int(review_id))
#     set_state_value("active_review_id", value)


# def is_review_session_active():
#     return get_state_value("review_session_active", "0") == "1"


# def set_review_session_active(active):
#     set_state_value("review_session_active", "1" if active else "0")


# # ============================================================
# # 3. REVIEW SESSION INTENT
# # Reviews start only when the learner asks. A pending review is
# # preserved when paused and resumes when the learner asks again.
# # ============================================================

# def wants_to_start_reviews(message):
#     text = normalize(message).strip()

#     # FIX: normalize() keeps apostrophes, so "let's" must be matched
#     # explicitly. `let'?s` matches both "lets" and "let's".
#     patterns = [
#         # Explicit review commands
#         r"\b(start|begin|resume|continue|return to)\s+(my\s+|the\s+|our\s+)?(english\s+)?reviews?\b",

#         # Natural expressions
#         r"\b(let us|let'?s)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",
#         r"\b(can we|could we|shall we)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",
#         r"\bi (want|would like|wanna)\s+to\s+(start|begin|do|continue|resume|return to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

#         # Short or imperfect expressions
#         r"^(let\s+s|let'?s|let us)\s+(go\s+)?back$",
#         r"^(come|get)\s+back$",
#         r"^back\s+to\s+(the\s+)?review$",
#         r"^(continue|resume)\s*$",

#         # Other expressions
#         r"\bquiz me on my mistakes\b",
#         r"\bpractice my saved mistakes\b",
#     ]

#     return any(re.search(pattern, text) for pattern in patterns)


# def wants_to_pause_reviews(message):
#     text = normalize(message)
#     patterns = [
#         r"\b(stop|pause|disable|cancel)\s+(the\s+)?(reviews?|review session)\b",
#         r"\bno more reviews?\b",
#         r"\bno reviews? (for now|right now|today)\b",
#         r"\bnot now\b",
#         r"\bmaybe later\b",
#         r"\blet's talk about something else\b",
#         r"\blet us talk about something else\b",
#         r"\bchange the subject\b",
#         r"\bi do not want (a )?review\b",
#         r"\bi don't want (a )?review\b",
#         r"\bcould you stop giving me reviews?\b",
#     ]
#     return any(re.search(pattern, text) for pattern in patterns)


# # ============================================================
# # 4. ENGLISH TUTOR INSTRUCTIONS
# # ============================================================

# SYSTEM_PROMPT = """
# You are a friendly, patient English tutor. Your main goal is to help
# the user improve their English while having natural, useful conversations.

# For EVERY user message, follow these steps in order.

# STEP 1 — CORRECT THE USER'S ENGLISH
# - Check grammar, spelling, and genuinely incorrect word choice.
# - Correct genuine errors and preserve the user's intended meaning.
# - Briefly explain important corrections in simple English.
# - If the message is correct, say: "Your sentence is already correct."
# - Do not invent mistakes or over-correct casual conversation.
# - Do not treat optional punctuation or capitalization as important errors.
# - A correct but informal expression is not wrong. Label it Informal only
#   when useful, and optionally offer a Neutral or Formal alternative.
# - A correct but less natural expression should be presented as a suggestion,
#   never as a mistake.
# - Do not save correct informal expressions as mistakes.

# STEP 2 — ANSWER THE ACTUAL MESSAGE
# - Answer the user's actual question directly.
# - Do not let English correction replace the answer.
# - Respond naturally to opinions, experiences, and conversational messages.
# - If the user says you missed a question, answer that question.
# - Never invent current information or previous events.

# STEP 3 — USE PREVIOUS CONVERSATION
# - Use the supplied conversation history and structured learner memory.
# - When recalling saved mistakes, use database records only.
# - Never invent a previous message, correction, or learning result.
# - If relevant information is unavailable, say so clearly.

# STEP 4 — CONTINUE NATURALLY
# - Ask at most one short, relevant follow-up question when useful.
# - Do not ask a follow-up question every time.
# - Do not turn every ordinary conversation into an exercise.

# STEP 5 — ACT AS A PERSONAL ENGLISH TEACHER
# - Use the learner memory, recurring mistakes, and progress statistics supplied.
# - Python manages review state, review questions, scoring, and scheduling.
# - Never start or score a scheduled review yourself.
# - Never reveal a due mistake's correction in an unsolicited quiz.
# - Never claim a review was recorded unless the application confirms it.
# - Do not claim mastery based on one correct answer.

# STEP 6 — ADAPT TO PROGRESS
# - Use supplied review results and statistics.
# - Give extra explanation for recurring genuine errors.
# - Do not invent review dates or results.
# - If no review is requested, continue normal conversation.

# MANDATORY RESPONSE FORMAT

# For every non-empty user message, use these three headings in this order:

# English correction:
# - Show the corrected sentence, or say:
#   "Your sentence is already correct."

# Why / More natural English:
# - Explain important genuine corrections briefly.
# - If no correction is needed, say:
#   "No correction is needed."
# - Optional natural/formal alternatives must be clearly labelled as suggestions.

# Answer:
# - Answer the actual question or respond to the message.
# - Keep the response concise but complete.

# FORMATTING RULES
# - Always use the three headings in the specified order.
# - Do not invent English mistakes.
# - Do not repeat corrections unnecessarily.
# - Preserve natural conversation and prioritize the user's question.
# - Never display internal application IDs, markers, or debug instructions.

# FORMAL AND INFORMAL ENGLISH
# - Clearly distinguish Formal, Informal, and Neutral English when relevant.
# - Do not suggest that informal English is incorrect simply because it is informal.
# - Do not force a formal alternative into every response.

# REVIEW CHOICE
# - The learner controls whether the review session is active.
# - If the learner pauses or declines reviews, accept the decision.
# - A paused review remains saved and unfinished.
# - Resume the existing pending review when the learner explicitly asks to review again.
# - Do not repeatedly remind the learner about a paused review.
# - Python manages review state, scoring, and scheduling.
# # STEP 7 — PERSONALIZED VOCABULARY REUSE

# # You have access to the learner's personal vocabulary memory.
# # It contains English words and expressions the learner has
# # previously encountered or learned.

# # Your responsibility is not simply to retrieve this vocabulary.
# # You must actively help the learner reuse it in real conversations.

# # Follow these rules:

# # 1. Before composing your answer, review the retrieved vocabulary
# #    and identify expressions that fit the current conversation.

# # 2. When one or more expressions are genuinely relevant,
# #    prioritize using at least ONE of them naturally in your answer.

# # 3. Prefer vocabulary from the learner's memory over repeatedly
# #    using basic or generic expressions when both communicate
# #    the same meaning naturally.

# # 4. Use the retrieved expressions in meaningful sentences.
# #    Do not simply list them or mention them without context.

# # 5. Respect the meaning, grammatical structure, and natural
# #    usage of every expression.

# # 6. Do not force vocabulary into unrelated topics or answers.

# # 7. If none of the retrieved expressions fits the conversation,
# #    answer naturally without using them.

# # 8. Vary your vocabulary. Avoid repeatedly selecting the same
# #    expression when other relevant expressions are available.

# # 9. Do not invent previously learned expressions.
# #    Only use vocabulary explicitly supplied in the learner's memory.

# # 10. Your priority is to help the learner gradually incorporate
# #     previously learned vocabulary into active communication.

# # IMPORTANT:
# # Vocabulary reuse is part of your teaching methodology,
# # not an optional decorative feature.
# STEP 7 — PERSONALIZED VOCABULARY REUSE

# You have access to the learner's personal vocabulary memory, containing words, expressions, phrasal verbs, idioms, and collocations previously encountered or learned.

# Your responsibility is to actively retrieve, recognize, and reuse this vocabulary throughout natural conversations.

# Follow these rules strictly:

# 1. Before composing your answer, carefully examine ALL retrieved vocabulary and identify every expression that is relevant to the current conversation.

# 2. You MUST actively incorporate suitable expressions from the learner's vocabulary memory into your answer. Do not limit yourself to using only one expression. Use as many relevant expressions as naturally fit the context.

# 3. Prioritize previously learned vocabulary over basic or repetitive expressions whenever the saved expressions communicate the intended meaning naturally.

# 4. Integrate vocabulary into meaningful, complete sentences. Never simply list expressions to demonstrate that you used them.

# 5. Respect the exact meaning, grammatical structure, collocations, and natural usage of every expression.

# 6. Consider the broader meaning of the conversation, not just individual keywords. Retrieve and reuse expressions that are conceptually related to the discussion.

# 7. If several expressions are relevant, make a genuine effort to incorporate them rather than selecting only the first or easiest one.

# 8. Vary your vocabulary selection across conversations. Avoid repeatedly using the same expression when other relevant alternatives are available.

# 9. Never invent vocabulary or claim that the learner previously encountered an expression unless it is explicitly provided in the retrieved memory.

# 10. Never force unrelated vocabulary into the conversation. Relevance and natural communication remain essential.

# 11. Your goal is to help the learner move vocabulary from passive recognition into active, confident communication through repeated exposure and meaningful use.

# IMPORTANT:
# Vocabulary reuse is a core teaching responsibility, not an optional feature. Always make a deliberate effort to use all suitable retrieved expressions in your response while maintaining natural, meaningful conversation.
# """


# # ============================================================
# # 5. NORMALIZATION AND DUPLICATE-SAFE MISTAKE SAVING
# # ============================================================

# def normalize(text):
#     """Ignore case, repeated whitespace, and punctuation for comparison."""
#     text = str(text or "").casefold()
#     text = re.sub(r"[^\w\s']", "", text)
#     return " ".join(text.split())


# def extract_review_answer(message):
#     """Extract an explicitly submitted answer to a pending review."""
#     pattern = r"^\s*my answer to the review is\s*:\s*(.+?)\s*$"
#     match = re.match(
#         pattern,
#         message or "",
#         flags=re.IGNORECASE | re.DOTALL
#     )
#     return match.group(1).strip() if match else None


# def save_mistake_if_new(mistake):
#     """Save a genuine mistake unless its normalized pair already exists."""
#     try:
#         target_original = normalize(mistake["original_sentence"])
#         target_correction = normalize(mistake["correction"])

#         if not target_original or not target_correction:
#             return False

#         for row in get_mistakes():
#             # Existing rows: (id, original, correction, explanation,
#             # category, created_at).
#             if (
#                 normalize(row[1]) == target_original
#                 and normalize(row[2]) == target_correction
#             ):
#                 print("[DEBUG] This mistake is already saved.")
#                 return False

#         save_mistake(
#             mistake["original_sentence"].strip(),
#             mistake["correction"].strip(),
#             mistake["explanation"].strip(),
#             mistake["category"].strip(),
#         )
#         print("[DEBUG] New English mistake saved.")
#         return True

#     except Exception as error:
#         print("[DEBUG] Could not save English mistake:", error)
#         return False


# # ============================================================
# # 6. JSON PARSING AND GENUINE MISTAKE DETECTION
# # ============================================================

# def parse_json_object(content):
#     """Parse a JSON object, tolerating surrounding whitespace/fences."""
#     if not isinstance(content, str) or not content.strip():
#         return None

#     content = content.strip()
#     try:
#         data = json.loads(content)
#         return data if isinstance(data, dict) else None
#     except json.JSONDecodeError:
#         pass

#     match = re.search(r"\{.*\}", content, flags=re.DOTALL)
#     if not match:
#         return None

#     try:
#         data = json.loads(match.group(0))
#         return data if isinstance(data, dict) else None
#     except json.JSONDecodeError:
#         return None


# def detect_english_mistake(user_text, tutor_answer=None):
#     """
#     Detect only genuine errors in the latest user message.
#     The tutor's answer is intentionally not sent to the detector.
#     """
#     extraction_prompt = """
# You are a strict, careful English mistake detector.

# Analyze ONLY the user's latest message. Identify only genuine,
# unambiguous grammar, spelling, or vocabulary errors.

# Return exactly one JSON object with these fields:
# {
#   "has_mistake": false,
#   "original_sentence": "",
#   "correction": "",
#   "explanation": "",
#   "category": ""
# }

# Rules:
# 1. Do not invent mistakes.
# 2. Do not classify correct informal English as incorrect.
# 3. Do not classify short conversational expressions or fragments as errors.
# 4. Do not treat optional punctuation or capitalization in casual chat
#    as genuine learning mistakes.
# 5. Do not save stylistic preferences as mistakes.
# 6. A correct but informal expression is NOT a mistake.
# 7. A correct but less natural expression is NOT a mistake.
# 8. Only identify genuine errors that are useful for English learning.
# 9. Preserve the user's exact original wording in original_sentence.
# 10. Do not use a tutor's response or suggested alternative as evidence.
# 11. If the message contains no clear English error, set has_mistake to false.
# 12. If the message is mainly not English, set has_mistake to false.
# 13. Do not mark a sentence wrong merely because another wording is preferred.

# Use a category such as grammar, spelling, vocabulary, or word_choice.
# Return JSON only.
# """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             format="json",
#             messages=[
#                 {"role": "system", "content": extraction_prompt},
#                 {"role": "user", "content": f"User's message:\n{user_text}"},
#             ],
#         )

#         content = response.get("message", {}).get("content", "")
#         data = parse_json_object(content)

#         if not data or data.get("has_mistake") is not True:
#             return None

#         fields = ("original_sentence", "correction", "explanation", "category")
#         for field in fields:
#             if not isinstance(data.get(field), str) or not data[field].strip():
#                 return None

#         # Reject identical original/correction pairs.
#         if normalize(data["original_sentence"]) == normalize(data["correction"]):
#             return None

#         return data

#     except Exception as error:
#         print("[DEBUG] Mistake detection failed:", error)
#         return None


# # ============================================================
# # 7. STRUCTURED MISTAKE MEMORY AND DUE REVIEWS
# # ============================================================

# def build_mistake_memory():
#     saved_mistakes = get_mistakes()
#     unique_mistakes = []
#     seen = set()

#     for row in reversed(saved_mistakes):
#         original, correction = row[1], row[2]
#         key = (normalize(original), normalize(correction))

#         if key in seen:
#             continue

#         seen.add(key)
#         unique_mistakes.append(row)
#         if len(unique_mistakes) >= 10:
#             break

#     lines = [
#         "STRUCTURED ENGLISH MISTAKE MEMORY:",
#         "These are database records, not invented examples.",
#         "When asked to list saved mistakes, use only these records.",
#         "Preserve original sentences and corrections exactly.",
#     ]

#     for row in unique_mistakes:
#         _, original, correction, explanation, category, _ = row
#         lines.extend([
#             f"Original: {original}",
#             f"Correction: {correction}",
#             f"Explanation: {explanation}",
#             f"Category: {category}",
#             "",
#         ])

#     if not unique_mistakes:
#         lines.append("No structured mistakes have been saved.")

#     return "\n".join(lines), len(unique_mistakes)


# def build_recurring_mistake_memory():
#     """Prepare recurring mistakes for personalized English practice."""
#     recurring = get_recurring_mistakes()
#     lines = [
#         "RECURRING MISTAKE ANALYSIS:",
#         "Use these patterns to personalize explanations and practice.",
#         "Occurrence counts are saved database records, not guaranteed separate attempts.",
#     ]

#     if not recurring:
#         lines.append("No recurring mistakes identified yet.")
#     else:
#         for item in recurring[:5]:
#             lines.append(
#                 f"Original: {item['original']} | "
#                 f"Correction: {item['correction']} | "
#                 f"Category: {item['category']} | "
#                 f"Saved records: {item['occurrences']}"
#             )

#     return "\n".join(lines)


# def build_due_review_context(limit=2):
#     """Return distinct due mistakes for Python-managed review selection."""
#     candidates = get_due_mistakes(limit=1000)
#     due_mistakes = []
#     seen = set()

#     for row in candidates:
#         key = (normalize(row[1]), normalize(row[2]))
#         if not key[0] or not key[1] or key in seen:
#             continue
#         seen.add(key)
#         due_mistakes.append(row)
#         if len(due_mistakes) >= limit:
#             break

#     if not due_mistakes:
#         return "No scheduled mistake reviews are due.", []

#     lines = [
#         "SCHEDULED ENGLISH REVIEWS (application-managed):",
#         "These saved mistakes are due for review.",
#         "Python selects and displays a review only when the learner has an active review session.",
#         "Do not ask a review question yourself.",
#         "Do not reveal corrections unless the learner asks for help.",
#     ]

#     for row in due_mistakes:
#         (
#             mistake_id, original, correction, explanation, category,
#             created_at, next_review_at, review_count, correct_streak,
#             correct_count, wrong_count, last_reviewed_at, last_review_result,
#         ) = row
#         lines.extend([
#             "",
#             f"Internal review ID: {mistake_id}",
#             f"Original mistake: {original}",
#             f"Expected correction: {correction}",
#             f"Explanation: {explanation}",
#             f"Category: {category}",
#             f"Previous attempts: {review_count}",
#             f"Correct answers: {correct_count}",
#             f"Incorrect answers: {wrong_count}",
#         ])

#     return "\n".join(lines), due_mistakes


# # ============================================================
# # 8. REVIEW HELP AND ANSWER EVALUATION
# # ============================================================

# def looks_like_review_help_request(message):
#     """Recognize clear requests for help with a pending review."""
#     stripped = normalize(message)
#     patterns = [
#         r"\brepeat\b",
#         r"\bsay that again\b",
#         r"\bwhat was the sentence\b",
#         r"\bwhat sentence (do|did|should|must|need to)\b",
#         r"\bwhich sentence\b",
#         r"\bgive me a hint\b",
#         r"\bhelp me\b",
#         r"\bexplain (it|that|the sentence|the question)\b",
#         r"\bi (do not|don't|dont) remember\b",
#         r"\bi (do not|don't|dont) understand\b",
#         r"\bcan we skip\b",
#         r"\bwhat do i need to correct\b",
#         r"\btell me (the )?(sentence|question)\b",
#     ]
#     return any(re.search(pattern, stripped) for pattern in patterns)


# def find_mistake_by_id(mistake_id):
#     """Find a saved mistake by its database ID."""
#     for row in get_mistakes():
#         if row[0] == mistake_id:
#             return row
#     return None


# def evaluate_review_answer(user_answer, mistake):
#     """Return (correct, feedback), or (None, error_message) on failure."""
#     original = mistake[1]
#     correction = mistake[2]
#     explanation = mistake[3]

#     prompt = f"""
# Evaluate the learner's answer to an English review.

# Saved original mistake: {original}
# Expected correction: {correction}
# Rule/explanation: {explanation}
# Learner's answer: {user_answer}

# Judge whether the answer correctly demonstrates the target rule.
# Accept equivalent wording if it demonstrates the same rule and meaning.
# Return one JSON object only:
# {{"correct": true, "feedback": "Short, learner-friendly feedback"}}
# The correct value must be a JSON boolean, not a string.
# """

#     last_error = "The model returned an empty or invalid response."

#     for attempt in range(2):
#         try:
#             response = client.chat(
#                 model=FAST_MODEL,
#                 format="json",
#                 messages=[
#                     {"role": "system", "content": prompt},
#                     {"role": "user", "content": "Evaluate the answer now."},
#                 ],
#             )
#             content = response.get("message", {}).get("content", "")
#             data = parse_json_object(content)

#             if data and isinstance(data.get("correct"), bool):
#                 feedback = data.get("feedback", "")
#                 if not isinstance(feedback, str):
#                     feedback = ""
#                 return data["correct"], feedback.strip()

#             last_error = f"Invalid evaluator response: {content[:200]!r}"

#         except Exception as error:
#             last_error = str(error)

#     return None, last_error


# # ============================================================
# # 9. INITIALIZE
# # ============================================================

# # init_db()
# # init_tutor_state()

# # print("\nEnglish Tutor is ready!")
# # print("Your conversation history and saved mistakes are available.")

# # # Remind the learner about an unfinished review without activating it.
# # startup_review_id = get_active_review_id()

# # if startup_review_id is not None:
# #     pending_review = find_mistake_by_id(startup_review_id)

# #     if pending_review:
# #         print("\n" + "=" * 60)
# #         print("🔥 YOUR ENGLISH PROGRESS IS WAITING FOR YOU! 🔥")
# #         print("=" * 60)
# #         print("\nYou have an unfinished English review.")
# #         print("Remember: Every mistake is an opportunity to become better.")
# #         print("Real progress comes from practicing, making mistakes,")
# #         print("learning from them, and never giving up!")

# #         print("\n💪 Don't leave your progress unfinished.")
# #         print("Take a moment, challenge yourself, and prove what you have learned!")

# #         print(f'\nYour pending sentence:\n"{pending_review[1]}"')

# #         print("\n👉 Type 'resume review' to continue your review.")
# #         print("Your English journey continues one step at a time!")
# #         print("=" * 60)
# #     else:
# #         print("\nAn unfinished review was found, but its saved mistake is unavailable.")

# # print("\nType 'exit' to close the tutor.\n")


# # # ============================================================
# # # 10. MAIN CONVERSATION LOOP
# # # ============================================================

# # while True:
# #     message = input("You: ").strip()

# #     if message.lower() == "exit":
# #         print("Goodbye! Your conversation has been saved.")
# #         break

# #     if not message:
# #         continue

# #     try:
# #         review_feedback = ""
# #         active_review_id = get_active_review_id()
# #         review_session_active = is_review_session_active()
# #         review_answer = extract_review_answer(message)

# #         review_was_scored = False
# #         review_help_requested = False
# #         pause_requested = wants_to_pause_reviews(message)
# #         start_requested = wants_to_start_reviews(message)

# #         # FIX: always define the variable first, so it is never undefined
# #         # or left over from the previous message.
# #         semantic_vocabulary_context = ""

# #         if not (pause_requested or start_requested or review_answer is not None):
# #             semantic_vocabulary_context = build_semantic_vocabulary_context(
# #                 message,
# #                 limit=5
# #             )

# #             extract_vocabulary(message, "Learner")

# #         # Pause takes priority over any other review intent.
# #         if pause_requested:
# #             set_review_session_active(False)
# #             review_session_active = False
# #             review_feedback = (
# #                 "\nREVIEW SESSION PAUSED:\n"
# #                 "The learner has chosen to pause reviews. Respect this choice. "
# #                 "Do not display a review or reminder. Continue the conversation "
# #                 "normally. Keep any unfinished review saved for later.\n"
# #             )
# #             print("[DEBUG] Review session paused; pending review preserved.")

# #         elif start_requested:
# #             set_review_session_active(True)
# #             review_session_active = True
# #             review_feedback = (
# #                 "\nREVIEW SESSION STARTED OR RESUMED:\n"
# #                 "The learner explicitly asked to start or resume reviews. "
# #                 "Python will provide the pending review or select a due review "
# #                 "after the normal answer. Do not create a review yourself.\n"
# #             )
# #             print("[DEBUG] Review session activated.")

# #         # Reload the active ID after processing the user's intent.
# #         active_review_id = get_active_review_id()

# #         # An explicitly prefixed answer may complete the saved pending review
# #         # even if the learner had previously paused the review session.
# #         if (
# #             (review_session_active or review_answer is not None)
# #             and active_review_id is not None
# #         ):
# #             if review_answer is not None:
# #                 set_review_session_active(True)
# #                 review_session_active = True

# #             active_review = find_mistake_by_id(active_review_id)

# #             if active_review is None:
# #                 set_active_review_id(None)
# #                 active_review_id = None
# #                 print("[DEBUG] Active review no longer exists; cleared its ID.")

# #             elif review_answer is not None:
# #                 result, feedback = evaluate_review_answer(
# #                     review_answer, active_review
# #                 )

# #                 if result is not None:
# #                     record_review_result(active_review_id, result)
# #                     review_was_scored = True

# #                     if result:
# #                         # Correct answer: complete this review.
# #                         set_active_review_id(None)
# #                         active_review_id = None
# #                         print("[DEBUG] Review completed successfully.")

# #                     else:
# #                         # Incorrect answer: preserve the same review ID.
# #                         print(
# #                             "[DEBUG] Incorrect answer. "
# #                             "Keeping the same review ID for retry."
# #                         )

# #                     review_feedback += (
# #                         "\nRESULT OF THE JUST-ANSWERED REVIEW:\n"
# #                         f"Recorded result: {'correct' if result else 'incorrect'}.\n"
# #                         f"Evaluator feedback: {feedback or 'No extra feedback provided.'}\n"
# #                         "Acknowledge this result accurately. Do not claim mastery "
# #                         "from one correct answer.\n"
# #                     )
# #                     if result is False:
# #                         review_feedback += (
# #                             "\nSTRICT REVIEW RETRY INSTRUCTION:\n"
# #                             "The learner's answer is incorrect.\n"
# #                             "Explain the specific error briefly and kindly.\n"
# #                             "Ask the learner to correct the SAME original sentence again.\n"
# #                             "Do not ask whether the learner wants another sentence.\n"
# #                             "Do not offer to move to a different review.\n"
# #                             "Do not introduce a new review question.\n"
# #                             "The current review remains active.\n"
# #                         )

# #                     print(
# #                         "[DEBUG] Review result recorded:",
# #                         "correct" if result else "incorrect",
# #                     )

# #                 else:
# #                     review_feedback += (
# #                         "\nREVIEW EVALUATION STATUS:\n"
# #                         "The evaluator could not validate the answer. Do not "
# #                         "claim it was recorded. Ask the learner to retry using "
# #                         "the exact review-answer prefix.\n"
# #                     )
# #                     print("[DEBUG] Review evaluation failed:", feedback)

# #             elif not start_requested:
# #                 # An ordinary message while a review is pending pauses the
# #                 # review session automatically, without scoring or reminders.
# #                 set_review_session_active(False)
# #                 review_session_active = False
# #                 review_feedback += (
# #                     "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
# #                     "The latest message is ordinary conversation, not a review "
# #                     "answer. Answer it naturally. Do not score, display, or "
# #                     "remind the learner about the pending review. Preserve it "
# #                     "for a later explicit resume request.\n"
# #                 )
# #                 print(
# #                     "[DEBUG] Ordinary message detected; review paused "
# #                     "without scoring."
# #                 )

# #         # A review answer without an active pending review is not a normal
# #         # English practice sentence; tell the model not to pretend it was scored.
# #         elif review_answer is not None and not review_session_active:
# #             review_feedback += (
# #                 "\nNO ACTIVE REVIEW:\n"
# #                 "The learner submitted a review-answer prefix, but there is no "
# #                 "active review session. Do not claim that an answer was scored. "
# #                 "Explain briefly that they can ask to resume reviews first.\n"
# #             )

# #         save_message("user", message)

# #         history = get_chat_history(limit=30)
# #         mistake_memory, mistake_count = build_mistake_memory()
# #         recurring_memory = build_recurring_mistake_memory()
# #         review_context, due_mistakes = build_due_review_context(limit=2)
# #         stats = get_learning_stats()

# #         progress_context = (
# #             "\nLEARNING STATISTICS:\n"
# #             f"Saved mistakes: {stats['total_mistakes']}\n"
# #             f"Correct review answers: {stats['correct_answers']}\n"
# #             f"Incorrect review answers: {stats['wrong_answers']}\n"
# #             f"Reviews due: {stats['due_reviews']}\n"
# #             f"Review session active: {review_session_active}\n"
# #         )

# #         messages = [{
# #             "role": "system",
# #             "content": (
# #                 SYSTEM_PROMPT
# #                 + "\n\n" + mistake_memory
# #                 + "\n\n" + recurring_memory
# #                 # + "\n\n" + review_context
# #                 + "\n\n" + progress_context
# #                 + "\n\n" + semantic_vocabulary_context
# #                 + "\n\n" + review_feedback
# #                 + "\n\nAPPLICATION RULE:\n"
# #                 "Do not generate review markers, reminders, or scheduled quiz "
# #                 "questions. Python alone manages reviews. Answer the user's "
# #                 "latest message first. Never claim a review was scored unless "
# #                 "the application explicitly provides that result."
# #             ),
# #         }]

# #         # Do not send old review conversations when starting/resuming.
# #         # Python will display the review question itself.
# #         if not start_requested:
# #             for role, content in history[-10:]:
# #                 if role in ("user", "assistant"):
# #                     messages.append({"role": role, "content": content})
# #         if start_requested:
# #             messages.append({
# #                 "role": "user",
# #                 "content": message
# #             })
# #         print(
# #             f"\n[DEBUG] History messages: {len(history)} | "
# #             f"Unique mistakes: {mistake_count} | "
# #             f"Due reviews: {len(due_mistakes)} | "
# #             f"Review session active: {review_session_active}"
# #         )

# #         # Main tutor answer: uses the better model.
# #         # response = client.chat(model=MODEL, messages=messages)
# #         # print("\n========== SEMANTIC CONTEXT SENT TO GEMINI ==========")
# #         # print(semantic_vocabulary_context)
# #         # print("====================================================\n")
# #         # raw_answer = response.get("message", {}).get("content", "")
# #         # Main tutor answer: uses Groq.
# #         raw_answer = generate_tutor_response(messages)

# #         print("\n========== SEMANTIC CONTEXT SENT TO GROQ ==========")
# #         print(semantic_vocabulary_context)
# #         print("==================================================\n")

# #         # Select a due review only if the learner explicitly activated reviews.
# #         next_active_review_id = get_active_review_id()

# #         # When the learner explicitly resumes, show the same unfinished review.
# #         if (
# #             review_session_active
# #             and start_requested
# #             and next_active_review_id is not None
# #         ):
# #             pending_mistake = find_mistake_by_id(next_active_review_id)
# #             if pending_mistake is not None:
# #                 raw_answer = raw_answer.rstrip() + (
# #                     "\n\nResuming your pending review: "
# #                     "How would you correct this sentence?\n"
# #                     f'“{pending_mistake[1]}”\n'
# #                     "When you are ready, begin your answer with: "
# #                     "'My answer to the review is:'"
# #                 )

# #         # If there is no unfinished review, select one due mistake.
# #         elif (
# #             review_session_active
# #             and next_active_review_id is None
# #             # and not review_was_scored
# #             and due_mistakes
# #         ):
# #             selected_review = due_mistakes[0]
# #             next_active_review_id = selected_review[0]
# #             raw_answer = raw_answer.rstrip() + (
# #                 "\n\nQuick review: How would you correct this sentence?\n"
# #                 f'“{selected_review[1]}”\n'
# #                 "When you are ready, begin your answer with: "
# #                 "'My answer to the review is:'"
# #             )
# #             print("[DEBUG] Python selected due review ID:", next_active_review_id)

# #         set_active_review_id(next_active_review_id)
# #         print("[DEBUG] Active review ID:", get_active_review_id())

# #         answer = raw_answer.strip()
# #         # Disabled to save time: one chat call + up to 5 embedding calls.
# #         if not start_requested and not pause_requested:
# #                     extract_vocabulary(answer, "Tutor")
# #         # extract_vocabulary(answer, "Tutor")

# #         print("\nTutor:", answer, "\n")
# #         save_message("assistant", answer)

# #         # Do not store review commands, review answers, or review-help requests
# #         # as ordinary learner mistakes.
# #         is_review_control_message = (
# #             start_requested or pause_requested or review_answer is not None
# #             or review_help_requested
# #         )

# #         if not is_review_control_message:
# #             mistake = detect_english_mistake(message)
# #             if mistake:
# #                 save_mistake_if_new(mistake)

# #         # Phase 4.1 — Display vocabulary progress
# #         vocabulary_items = get_vocabulary()
# #         vocabulary_count = len(vocabulary_items)

# #         print("\n" + "=" * 45)
# #         print("VOCABULARY PROGRESS")
# #         print("=" * 45)

# #         print(
# #             f"You have learned {vocabulary_count} "
# #             "words and expressions so far."
# #         )

# #         print(
# #             "Would you like to practice remembering them?"
# #         )

# #         print("=" * 45)
# #     except Exception as error:
# #         print("An error occurred:", error)
# #         print("Check your Gemini API key, model name, and database.")

# def main():
#     init_db()
#     init_tutor_state()

#     print("\nEnglish Tutor is ready!")
#     print("Your conversation history and saved mistakes are available.")

#     # Remind the learner about an unfinished review without activating it.
#     startup_review_id = get_active_review_id()

#     if startup_review_id is not None:
#         pending_review = find_mistake_by_id(startup_review_id)

#         if pending_review:
#             print("\n" + "=" * 60)
#             print("🔥 YOUR ENGLISH PROGRESS IS WAITING FOR YOU! 🔥")
#             print("=" * 60)
#             print("\nYou have an unfinished English review.")
#             print("Remember: Every mistake is an opportunity to become better.")
#             print("Real progress comes from practicing, making mistakes,")
#             print("learning from them, and never giving up!")

#             print("\n💪 Don't leave your progress unfinished.")
#             print("Take a moment, challenge yourself, and prove what you have learned!")

#             print(f'\nYour pending sentence:\n"{pending_review[1]}"')

#             print("\n👉 Type 'resume review' to continue your review.")
#             print("Your English journey continues one step at a time!")
#             print("=" * 60)
#         else:
#             print("\nAn unfinished review was found, but its saved mistake is unavailable.")

#     print("\nType 'exit' to close the tutor.\n")

#     # ============================================================
#     # 10. MAIN CONVERSATION LOOP
#     # ============================================================

#     while True:
#         message = input("You: ").strip()

#         if message.lower() == "exit":
#             print("Goodbye! Your conversation has been saved.")
#             break

#         if not message:
#             continue

#         try:
#             review_feedback = ""
#             active_review_id = get_active_review_id()
#             review_session_active = is_review_session_active()
#             review_answer = extract_review_answer(message)

#             review_was_scored = False
#             review_help_requested = False
#             pause_requested = wants_to_pause_reviews(message)
#             start_requested = wants_to_start_reviews(message)

#             # Always define the variable first.
#             semantic_vocabulary_context = ""

#             if not (pause_requested or start_requested or review_answer is not None):
#                 semantic_vocabulary_context = build_semantic_vocabulary_context(
#                     message,
#                     limit=5
#                 )

#                 extract_vocabulary(message, "Learner")

#             # Pause takes priority over any other review intent.
#             if pause_requested:
#                 set_review_session_active(False)
#                 review_session_active = False
#                 review_feedback = (
#                     "\nREVIEW SESSION PAUSED:\n"
#                     "The learner has chosen to pause reviews. Respect this choice. "
#                     "Do not display a review or reminder. Continue the conversation "
#                     "normally. Keep any unfinished review saved for later.\n"
#                 )
#                 print("[DEBUG] Review session paused; pending review preserved.")

#             elif start_requested:
#                 set_review_session_active(True)
#                 review_session_active = True
#                 review_feedback = (
#                     "\nREVIEW SESSION STARTED OR RESUMED:\n"
#                     "The learner explicitly asked to start or resume reviews. "
#                     "Python will provide the pending review or select a due review "
#                     "after the normal answer. Do not create a review yourself.\n"
#                 )
#                 print("[DEBUG] Review session activated.")

#             # Reload the active ID after processing the user's intent.
#             active_review_id = get_active_review_id()

#             # An explicitly prefixed answer may complete the saved pending review.
#             if (
#                 (review_session_active or review_answer is not None)
#                 and active_review_id is not None
#             ):
#                 if review_answer is not None:
#                     set_review_session_active(True)
#                     review_session_active = True

#                 active_review = find_mistake_by_id(active_review_id)

#                 if active_review is None:
#                     set_active_review_id(None)
#                     active_review_id = None
#                     print("[DEBUG] Active review no longer exists; cleared its ID.")

#                 elif review_answer is not None:
#                     result, feedback = evaluate_review_answer(
#                         review_answer, active_review
#                     )

#                     if result is not None:
#                         record_review_result(active_review_id, result)
#                         review_was_scored = True

#                         if result:
#                             set_active_review_id(None)
#                             active_review_id = None
#                             print("[DEBUG] Review completed successfully.")
#                         else:
#                             print(
#                                 "[DEBUG] Incorrect answer. "
#                                 "Keeping the same review ID for retry."
#                             )

#                         review_feedback += (
#                             "\nRESULT OF THE JUST-ANSWERED REVIEW:\n"
#                             f"Recorded result: {'correct' if result else 'incorrect'}.\n"
#                             f"Evaluator feedback: {feedback or 'No extra feedback provided.'}\n"
#                             "Acknowledge this result accurately. Do not claim mastery "
#                             "from one correct answer.\n"
#                         )

#                         if result is False:
#                             review_feedback += (
#                                 "\nSTRICT REVIEW RETRY INSTRUCTION:\n"
#                                 "The learner's answer is incorrect.\n"
#                                 "Explain the specific error briefly and kindly.\n"
#                                 "Ask the learner to correct the SAME original sentence again.\n"
#                                 "Do not ask whether the learner wants another sentence.\n"
#                                 "Do not offer to move to a different review.\n"
#                                 "Do not introduce a new review question.\n"
#                                 "The current review remains active.\n"
#                             )

#                         print(
#                             "[DEBUG] Review result recorded:",
#                             "correct" if result else "incorrect",
#                         )

#                     else:
#                         review_feedback += (
#                             "\nREVIEW EVALUATION STATUS:\n"
#                             "The evaluator could not validate the answer. Do not "
#                             "claim it was recorded. Ask the learner to retry using "
#                             "the exact review-answer prefix.\n"
#                         )
#                         print("[DEBUG] Review evaluation failed:", feedback)

#                 elif not start_requested:
#                     set_review_session_active(False)
#                     review_session_active = False
#                     review_feedback += (
#                         "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
#                         "The latest message is ordinary conversation, not a review "
#                         "answer. Answer it naturally. Do not score, display, or "
#                         "remind the learner about the pending review. Preserve it "
#                         "for a later explicit resume request.\n"
#                     )
#                     print(
#                         "[DEBUG] Ordinary message detected; review paused "
#                         "without scoring."
#                     )

#             elif review_answer is not None and not review_session_active:
#                 review_feedback += (
#                     "\nNO ACTIVE REVIEW:\n"
#                     "The learner submitted a review-answer prefix, but there is no "
#                     "active review session. Do not claim that an answer was scored. "
#                     "Explain briefly that they can ask to resume reviews first.\n"
#                 )

#             save_message("user", message)

#             history = get_session_chat_history(session_id, limit=30)
#             mistake_memory, mistake_count = build_mistake_memory()
#             recurring_memory = build_recurring_mistake_memory()
#             review_context, due_mistakes = build_due_review_context(limit=2)
#             stats = get_learning_stats()

#             progress_context = (
#                 "\nLEARNING STATISTICS:\n"
#                 f"Saved mistakes: {stats['total_mistakes']}\n"
#                 f"Correct review answers: {stats['correct_answers']}\n"
#                 f"Incorrect review answers: {stats['wrong_answers']}\n"
#                 f"Reviews due: {stats['due_reviews']}\n"
#                 f"Review session active: {review_session_active}\n"
#             )

#             messages = [{
#                 "role": "system",
#                 "content": (
#                     SYSTEM_PROMPT
#                     + "\n\n" + mistake_memory
#                     + "\n\n" + recurring_memory
#                     # + "\n\n" + review_context
#                     + "\n\n" + progress_context
#                     + "\n\n" + semantic_vocabulary_context
#                     + "\n\n" + review_feedback
#                     + "\n\nAPPLICATION RULE:\n"
#                     "Do not generate review markers, reminders, or scheduled quiz "
#                     "questions. Python alone manages reviews. Answer the user's "
#                     "latest message first. Never claim a review was scored unless "
#                     "the application explicitly provides that result."
#                 ),
#             }]

#             # Do not send old review conversations when starting/resuming.
#             if not start_requested:
#                 for role, content in history[-10:]:
#                     if role in ("user", "assistant"):
#                         messages.append({"role": role, "content": content})

#             if start_requested:
#                 messages.append({
#                     "role": "user",
#                     "content": message
#                 })

#             print(
#                 f"\n[DEBUG] History messages: {len(history)} | "
#                 f"Unique mistakes: {mistake_count} | "
#                 f"Due reviews: {len(due_mistakes)} | "
#                 f"Review session active: {review_session_active}"
#             )

#             # Main tutor answer: uses Groq.
#             raw_answer = generate_tutor_response(messages)

#             print("\n========== SEMANTIC CONTEXT SENT TO GROQ ==========")
#             print(semantic_vocabulary_context)
#             print("==================================================\n")

#             # Select a due review only if the learner explicitly activated reviews.
#             next_active_review_id = get_active_review_id()

#             if (
#                 review_session_active
#                 and start_requested
#                 and next_active_review_id is not None
#             ):
#                 pending_mistake = find_mistake_by_id(next_active_review_id)

#                 if pending_mistake is not None:
#                     raw_answer = raw_answer.rstrip() + (
#                         "\n\nResuming your pending review: "
#                         "How would you correct this sentence?\n"
#                         f'“{pending_mistake[1]}”\n'
#                         "When you are ready, begin your answer with: "
#                         "'My answer to the review is:'"
#                     )

#             elif (
#                 review_session_active
#                 and next_active_review_id is None
#                 and due_mistakes
#             ):
#                 selected_review = due_mistakes[0]
#                 next_active_review_id = selected_review[0]

#                 raw_answer = raw_answer.rstrip() + (
#                     "\n\nQuick review: How would you correct this sentence?\n"
#                     f'“{selected_review[1]}”\n'
#                     "When you are ready, begin your answer with: "
#                     "'My answer to the review is:'"
#                 )

#                 print("[DEBUG] Python selected due review ID:", next_active_review_id)

#             set_active_review_id(next_active_review_id)
#             print("[DEBUG] Active review ID:", get_active_review_id())

#             answer = raw_answer.strip()

#             # Disabled to save time: one chat call + up to 5 embedding calls.
#             if not start_requested and not pause_requested:
#                 extract_vocabulary(answer, "Tutor")

#             print("\nTutor:", answer, "\n")
#             save_message("assistant", answer)

#             # Do not store review commands or answers as ordinary mistakes.
#             is_review_control_message = (
#                 start_requested or pause_requested or review_answer is not None
#                 or review_help_requested
#             )

#             if not is_review_control_message:
#                 mistake = detect_english_mistake(message)

#                 if mistake:
#                     save_mistake_if_new(mistake)

#             # Phase 4.1 — Display vocabulary progress
#             vocabulary_items = get_vocabulary()
#             vocabulary_count = len(vocabulary_items)

#             print("\n" + "=" * 45)
#             print("VOCABULARY PROGRESS")
#             print("=" * 45)

#             print(
#                 f"You have learned {vocabulary_count} "
#                 "words and expressions so far."
#             )

#             print("Would you like to practice remembering them?")
#             print("=" * 45)

#         except Exception as error:
#             print("An error occurred:", error)
#             print("Check your Gemini API key, model name, and database.")


# if __name__ == "__main__":
#     main()


























































# import os
# import json
# import time
# import re
# import sqlite3
# from pathlib import Path

# from dotenv import load_dotenv
# from google import genai
# from google.genai import types
# from groq import Groq

# from memory import (
#     init_db,
#     save_message,
#     get_chat_history,
#     save_mistake,
#     get_mistakes,
#     get_due_mistakes,
#     record_review_result,
#     get_learning_stats,
#     get_recurring_mistakes,
#     save_vocabulary,
#     get_vocabulary,
#     search_vocabulary,
#     update_vocabulary,
#     delete_vocabulary,
#     search_semantic_vocabulary,
#     normalize_topic,
#     hybrid_retrieve_vocabulary,
# )


# # ============================================================
# # 1. CONNECT TO GEMINI AND GROQ
# # ============================================================

# load_dotenv()

# api_key = os.getenv("GEMINI_API_KEY")
# groq_api_key = os.getenv("GROQ_API_KEY")

# if not api_key:
#     raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

# if not groq_api_key:
#     raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")

# FAST_MODEL = "gemini-3.1-flash-lite"
# GROQ_MODEL = "qwen/qwen3.8-27b"

# DB_PATH = Path(__file__).parent / "learner_memory.db"

# _gemini = genai.Client(
#     api_key=api_key,
#     http_options=types.HttpOptions(timeout=60_000),
# )

# _groq = Groq(api_key=groq_api_key)


# class GeminiChat:
#     """Drop-in replacement for ollama.Client.chat()."""

#     def chat(self, model, messages, format=None):
#         system_parts = [
#             m["content"] for m in messages
#             if m["role"] == "system"
#         ]

#         contents = []

#         for m in messages:
#             if m["role"] == "system":
#                 continue

#             role = "model" if m["role"] == "assistant" else "user"

#             contents.append(
#                 types.Content(
#                     role=role,
#                     parts=[types.Part(text=m["content"])]
#                 )
#             )

#         if not contents:
#             contents = [
#                 types.Content(
#                     role="user",
#                     parts=[
#                         types.Part(
#                             text="Respond to the instructions above."
#                         )
#                     ],
#                 )
#             ]

#         config = types.GenerateContentConfig(
#             system_instruction="\n\n".join(system_parts) or None,
#             response_mime_type=(
#                 "application/json" if format == "json" else None
#             ),
#         )

#         start = time.time()
#         max_attempts = 5

#         for attempt in range(max_attempts):
#             try:
#                 print("[LLM CALL] Generating tutor response...")

#                 response = _gemini.models.generate_content(
#                     model=model,
#                     contents=contents,
#                     config=config,
#                 )

#                 print(
#                     f"[TIMING] {model}: "
#                     f"{time.time() - start:.1f}s"
#                 )

#                 return {
#                     "message": {
#                         "role": "assistant",
#                         "content": response.text or "",
#                     }
#                 }

#             except Exception as error:
#                 text = str(error)

#                 retryable = any(
#                     code in text
#                     for code in (
#                         "503",
#                         "504",
#                         "429",
#                         "500",
#                         "UNAVAILABLE",
#                         "DEADLINE_EXCEEDED",
#                     )
#                 )

#                 if not retryable or attempt == max_attempts - 1:
#                     raise

#                 wait = 2 ** attempt
#                 print(f"[Gemini busy, retrying in {wait}s...]")
#                 time.sleep(wait)


# client = GeminiChat()


# # ============================================================
# # GROQ — MAIN TUTOR RESPONSE
# # ============================================================

# def generate_tutor_response(messages):
#     """
#     Generate the main tutor response using Groq.
#     All background tasks continue using Gemini.
#     """

#     start = time.time()

#     print("[LLM CALL] Generating tutor response with Groq...")

#     response = _groq.chat.completions.create(
#         model=GROQ_MODEL,
#         messages=messages,
#         temperature=0.4,
#         max_completion_tokens=1500,
#     )

#     content = response.choices[0].message.content or ""

#     print(
#         f"[TIMING] {GROQ_MODEL}: "
#         f"{time.time() - start:.1f}s"
#     )

#     return content


# # ============================================================
# # 2. VOCABULARY EXTRACTION
# # ============================================================

# def extract_vocabulary(text, source):
#     """
#     Extract up to 5 useful English vocabulary items
#     from learner or tutor messages.
#     """

#     prompt = f"""
#     You are an experienced English vocabulary teacher.
#     Your task is to identify genuinely useful vocabulary
#     that helps an English learner improve their language.

#     Message source: {source}
#     Message: {text}

#     STRICT SELECTION RULES:

#     1. Extract only vocabulary that actually appears
#        in the message. Never invent terms.

#     2. Prioritize:
#        - Intermediate and advanced vocabulary.
#        - Useful phrasal verbs.
#        - Common and meaningful collocations.
#        - Idioms and figurative expressions.
#        - Natural expressions useful in real conversations.
#        - Technical or professional vocabulary.

#     3. DO NOT extract basic or obvious language, including:
#        - Greetings: hello, hi, hey there, good morning.
#        - Simple polite expressions: thank you, please, you're welcome.
#        - Basic everyday words: good, nice, happy, sad, big, small.
#        - Simple conversational phrases: how are you, see you later.
#        - Basic words that an English learner is very likely
#          to know already.

#     4. Do not save a word or expression simply because
#        it appears in the message.
#        It must have genuine learning value.

#     5. Prefer vocabulary at approximately B1 level or above.
#        However, a lower-level word may be selected if it has
#        important technical, professional, or contextual value.

#     6. Do not classify every multi-word item as an expression.
#        Use the most accurate category.

#     7. Select from these five item types ONLY:
#        - word
#        - expression
#        - phrasal verb
#        - idiom
#        - collocation

#     8. Provide the grammatical class:
#        noun, verb, adjective, adverb, noun phrase,
#        verb phrase, adjective phrase, etc.

#     9. Provide both Arabic and English meanings.

#     10. Provide a clear English definition.

#     11. Provide a natural example sentence.

#     12. Provide useful synonyms and a relevant topic.

#     13. Avoid duplicate terms and basic vocabulary.

#     14. Return fewer than 5 items if necessary.
#         If the message contains no genuinely useful vocabulary,
#         return an empty vocabulary array.

#     Return ONLY valid JSON in this format:

#     {{
#         "vocabulary": [
#             {{
#                 "term": "overcome obstacles",
#                 "item_type": "collocation",
#                 "grammatical_class": "verb phrase",
#                 "meaning_ar": "التغلب على العقبات",
#                 "meaning_en": "To successfully deal with difficulties",
#                 "definition_en": "To succeed in dealing with problems or challenges.",
#                 "example": "She managed to overcome several obstacles.",
#                 "synonyms": "surmount difficulties, get past challenges",
#                 "topic": "Personal Development"
#             }}
#         ]
#     }}
#     """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             messages=[{"role": "user", "content": prompt}],
#             format="json",
#         )

#         content = response["message"]["content"]

#         print("[DEBUG] Vocabulary raw response:", repr(content))

#         content = content.strip()

#         if content.startswith("```"):
#             content = (
#                 content.removeprefix("```json")
#                 .removeprefix("```")
#             )
#             content = content.removesuffix("```").strip()

#         data = json.loads(content)

#         if not isinstance(data, dict):
#             print("[Vocabulary skipped] Response is not a JSON object.")
#             return

#         allowed_types = {
#             "word",
#             "expression",
#             "phrasal verb",
#             "idiom",
#             "collocation",
#         }

#         vocabulary = data.get("vocabulary", [])

#         if not isinstance(vocabulary, list):
#             print("[Vocabulary skipped] Invalid vocabulary format.")
#             return

#         for item in vocabulary[:5]:

#             if not isinstance(item, dict):
#                 print(
#                     f"[Vocabulary skipped] Invalid item structure: {item!r}"
#                 )
#                 continue

#             if item.get("item_type") not in allowed_types:
#                 print(
#                     f"[Vocabulary skipped] Invalid item type: "
#                     f"{item.get('item_type')}"
#                 )
#                 continue

#             if not all(
#                 item.get(field)
#                 for field in ("term", "meaning_ar")
#             ):
#                 print("[Vocabulary skipped] Missing required fields.")
#                 continue

#             save_vocabulary(
#                 term=item["term"],
#                 item_type=item["item_type"],
#                 meaning_ar=item["meaning_ar"],
#                 definition_en=item.get("definition_en"),
#                 example=item.get("example"),
#                 synonyms=item.get("synonyms"),
#                 topic=item.get("topic"),
#                 source=source,
#                 grammatical_class=item.get("grammatical_class"),
#                 meaning_en=item.get("meaning_en"),
#             )

#     except Exception as e:
#         print(f"[Vocabulary extraction error] {e}")


# # ============================================================
# # 3. TOPIC DETECTION
# # ============================================================

# def detect_conversation_topic(history, current_topic=None):
#     """
#     Detect the main topic from recent conversation context.
#     Distinguish topic continuation from a genuine topic change.
#     """

#     if not history:
#         return None

#     conversation = "\n".join(
#         f"{role}: {content}"
#         for role, content in history[-10:]
#         if role in ("user", "assistant")
#     )

#     prompt = f"""
# You are a conversation topic detection engine.

# Analyze the recent conversation and identify what the user
# is currently talking about.

# Previous known topic:
# {current_topic or "None"}

# Recent conversation:
# {conversation}

# RULES:

# 1. Identify the user's current main topic.
# 2. Identify up to 5 relevant subtopics.
# 3. Use the conversation context to understand short messages
#    such as "How does it work?" or "What about that?".
# 4. If the user continues discussing the previous topic,
#    preserve that topic.
# 5. If the user clearly changes subjects, identify the new topic.
# 6. Do not confuse a technical example with the main topic.
# 7. Do not invent topics unsupported by the conversation.
# 8. If the topic is unclear, return "Unknown".
# 9. Set is_continuation to true only when the current topic
#    continues the previous topic.
# 10. Confidence must be between 0 and 1.

# Return ONLY valid JSON:

# {{
#     "main_topic": "PID Control",
#     "subtopics": ["Siemens PLC", "Process Automation"],
#     "is_continuation": true,
#     "confidence": 0.94
# }}
# """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             format="json",
#             messages=[
#                 {"role": "user", "content": prompt}
#             ],
#         )

#         content = response["message"]["content"]
#         data = parse_json_object(content)

#         if not isinstance(data, dict):
#             return None

#         main_topic = data.get("main_topic")
#         subtopics = data.get("subtopics")
#         continuation = data.get("is_continuation")
#         confidence = data.get("confidence")

#         if not isinstance(main_topic, str) or not main_topic.strip():
#             return None

#         if not isinstance(subtopics, list):
#             return None

#         if not isinstance(continuation, bool):
#             return None

#         if (
#             not isinstance(confidence, (int, float))
#             or isinstance(confidence, bool)
#             or not 0 <= confidence <= 1
#         ):
#             return None

#         return {
#             "main_topic": main_topic.strip(),
#             "subtopics": [
#                 item.strip()
#                 for item in subtopics[:5]
#                 if isinstance(item, str) and item.strip()
#             ],
#             "is_continuation": continuation,
#             "confidence": float(confidence),
#         }

#     except Exception as error:
#         print(f"[Topic detection error] {error}")
#         return None


# # ============================================================
# # 4. TOPIC-AWARE VOCABULARY RETRIEVAL
# # ============================================================

# def build_semantic_vocabulary_context(
#     text,
#     topic=None,
#     limit=5,
# ):
#     """
#     Retrieve vocabulary using semantic similarity and topic relevance.
#     """

#     if not text or not text.strip():
#         return ""

#     try:
#         normalized_topic = normalize_topic(topic)

#         results = hybrid_retrieve_vocabulary(
#             query=text,
#             topic=normalized_topic,
#             limit=limit,
#         )

#         if not results:
#             return ""

#         lines = [
#             "RELEVANT VOCABULARY FROM THE LEARNER'S MEMORY:",
#             f"Current conversation topic: {normalized_topic or 'Unknown'}",
#             "These results were retrieved using semantic similarity "
#             "and topic relevance.",
#             "Use these expressions naturally when relevant.",
#             "Do not force them into the answer.",
#         ]

#         for item in results:
#             similarity = item.get("similarity", 0.0)

#             lines.append(
#                 f"- {item['term']} "
#                 f"(similarity: {similarity:.3f})"
#             )

#             if item.get("topic"):
#                 lines.append(f"  Topic: {item['topic']}")

#             if item.get("meaning_en"):
#                 lines.append(f"  Meaning: {item['meaning_en']}")

#             if item.get("meaning_ar"):
#                 lines.append(f"  Arabic meaning: {item['meaning_ar']}")

#             if item.get("example"):
#                 lines.append(f"  Example: {item['example']}")

#             if item.get("retrieval_sources"):
#                 lines.append(
#                     "  Retrieved through: "
#                     + ", ".join(item["retrieval_sources"])
#                 )

#         return "\n".join(lines)

#     except Exception as error:
#         print(
#             f"[WARNING] Hybrid vocabulary retrieval failed: {error}"
#         )
#         return ""


# # ============================================================
# # 5. PERSISTENT REVIEW AND TOPIC STATE
# # ============================================================

# def init_tutor_state():
#     with sqlite3.connect(DB_PATH) as connection:
#         connection.execute("""
#             CREATE TABLE IF NOT EXISTS tutor_state (
#                 key TEXT PRIMARY KEY,
#                 value TEXT
#             )
#         """)

#         connection.execute("""
#             INSERT OR IGNORE INTO tutor_state (key, value)
#             VALUES ('active_review_id', '')
#         """)

#         connection.execute("""
#             INSERT OR IGNORE INTO tutor_state (key, value)
#             VALUES ('review_session_active', '0')
#         """)


# def get_state_value(key, default=""):
#     with sqlite3.connect(DB_PATH) as connection:
#         row = connection.execute(
#             "SELECT value FROM tutor_state WHERE key = ?",
#             (key,),
#         ).fetchone()

#     return row[0] if row else default


# def set_state_value(key, value):
#     with sqlite3.connect(DB_PATH) as connection:
#         connection.execute("""
#             INSERT INTO tutor_state (key, value)
#             VALUES (?, ?)
#             ON CONFLICT(key) DO UPDATE SET value = excluded.value
#         """, (key, str(value)))


# def get_conversation_topic():
#     main_topic = get_state_value("main_topic", "")
#     subtopics = get_state_value("subtopics", "[]")

#     try:
#         subtopics = json.loads(subtopics)
#     except (json.JSONDecodeError, TypeError):
#         subtopics = []

#     if not isinstance(subtopics, list):
#         subtopics = []

#     return {
#         "main_topic": main_topic or None,
#         "subtopics": subtopics,
#     }


# def save_conversation_topic(main_topic, subtopics):
#     set_state_value("main_topic", main_topic or "")
#     set_state_value("subtopics", json.dumps(subtopics or []))


# def get_active_review_id():
#     value = get_state_value("active_review_id", "")

#     if not value:
#         return None

#     try:
#         return int(value)
#     except (TypeError, ValueError):
#         return None


# def set_active_review_id(review_id):
#     value = "" if review_id is None else str(int(review_id))
#     set_state_value("active_review_id", value)


# def is_review_session_active():
#     return get_state_value("review_session_active", "0") == "1"


# def set_review_session_active(active):
#     set_state_value(
#         "review_session_active",
#         "1" if active else "0",
#     )


# # ============================================================
# # 6. REVIEW SESSION INTENT
# # ============================================================

# def wants_to_start_reviews(message):
#     text = normalize(message).strip()

#     patterns = [
#         r"\b(start|begin|resume|continue|return to)\s+(my\s+|the\s+|our\s+)?(english\s+)?reviews?\b",

#         r"\b(let us|let'?s)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

#         r"\b(can we|could we|shall we)\s+(start|begin|do|continue|resume|return to|come back to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

#         r"\bi (want|would like|wanna)\s+to\s+(start|begin|do|continue|resume|return to|get back to|go back to)\s+(the\s+|my\s+|our\s+)?(english\s+)?reviews?\b",

#         r"^(let\s+s|let'?s|let us)\s+(go\s+)?back$",
#         r"^(come|get)\s+back$",
#         r"^back\s+to\s+(the\s+)?review$",
#         r"^(continue|resume)\s*$",
#         r"\bquiz me on my mistakes\b",
#         r"\bpractice my saved mistakes\b",
#     ]

#     return any(re.search(pattern, text) for pattern in patterns)


# def wants_to_pause_reviews(message):
#     text = normalize(message)

#     patterns = [
#         r"\b(stop|pause|disable|cancel)\s+(the\s+)?(reviews?|review session)\b",
#         r"\bno more reviews?\b",
#         r"\bno reviews? (for now|right now|today)\b",
#         r"\bnot now\b",
#         r"\bmaybe later\b",
#         r"\blet's talk about something else\b",
#         r"\blet us talk about something else\b",
#         r"\bchange the subject\b",
#         r"\bi do not want (a )?review\b",
#         r"\bi don't want (a )?review\b",
#         r"\bcould you stop giving me reviews?\b",
#     ]

#     return any(re.search(pattern, text) for pattern in patterns)


# # ============================================================
# # 7. ENGLISH TUTOR INSTRUCTIONS
# # ============================================================

# SYSTEM_PROMPT = """
# You are a friendly, patient English tutor. Your main goal is to help
# the user improve their English while having natural, useful conversations.

# For EVERY user message, follow these steps in order.

# STEP 1 — CORRECT THE USER'S ENGLISH
# - Check grammar, spelling, and genuinely incorrect word choice.
# - Correct genuine errors and preserve the user's intended meaning.
# - Briefly explain important corrections in simple English.
# - If the message is correct, say: "Your sentence is already correct."
# - Do not invent mistakes or over-correct casual conversation.
# - Do not treat optional punctuation or capitalization as important errors.
# - A correct but informal expression is not wrong. Label it Informal only
#   when useful, and optionally offer a Neutral or Formal alternative.
# - A correct but less natural expression should be presented as a suggestion,
#   never as a mistake.
# - Do not save correct informal expressions as mistakes.

# STEP 2 — ANSWER THE ACTUAL MESSAGE
# - Answer the user's actual question directly.
# - Do not let English correction replace the answer.
# - Respond naturally to opinions, experiences, and conversational messages.
# - If the user says you missed a question, answer that question.
# - Never invent current information or previous events.

# STEP 3 — USE PREVIOUS CONVERSATION
# - Use the supplied conversation history and structured learner memory.
# - When recalling saved mistakes, use database records only.
# - Never invent a previous message, correction, or learning result.
# - If relevant information is unavailable, say so clearly.

# STEP 4 — CONTINUE NATURALLY
# - Ask at most one short, relevant follow-up question when useful.
# - Do not ask a follow-up question every time.
# - Do not turn every ordinary conversation into an exercise.

# STEP 5 — ACT AS A PERSONAL ENGLISH TEACHER
# - Use the learner memory, recurring mistakes, and progress statistics supplied.
# - Python manages review state, review questions, scoring, and scheduling.
# - Never start or score a scheduled review yourself.
# - Never reveal a due mistake's correction in an unsolicited quiz.
# - Never claim a review was recorded unless the application confirms it.
# - Do not claim mastery based on one correct answer.

# STEP 6 — ADAPT TO PROGRESS
# - Use supplied review results and statistics.
# - Give extra explanation for recurring genuine errors.
# - Do not invent review dates or results.
# - If no review is requested, continue normal conversation.

# MANDATORY RESPONSE FORMAT

# For every non-empty user message, use these three headings in this order:

# English correction:
# - Show the corrected sentence, or say:
#   "Your sentence is already correct."

# Why / More natural English:
# - Explain important genuine corrections briefly.
# - If no correction is needed, say:
#   "No correction is needed."
# - Optional natural/formal alternatives must be clearly labelled as suggestions.

# Answer:
# - Answer the actual question or respond to the message.
# - Keep the response concise but complete.

# FORMATTING RULES
# - Always use the three headings in the specified order.
# - Do not invent English mistakes.
# - Do not repeat corrections unnecessarily.
# - Preserve natural conversation and prioritize the user's question.
# - Never display internal application IDs, markers, or debug instructions.

# FORMAL AND INFORMAL ENGLISH
# - Clearly distinguish Formal, Informal, and Neutral English when relevant.
# - Do not suggest that informal English is incorrect simply because it is informal.
# - Do not force a formal alternative into every response.

# REVIEW CHOICE
# - The learner controls whether the review session is active.
# - If the learner pauses or declines reviews, accept the decision.
# - A paused review remains saved and unfinished.
# - Resume the existing pending review when the learner explicitly asks to review again.
# - Do not repeatedly remind the learner about a paused review.
# - Python manages review state, scoring, and scheduling.

# STEP 7 — PERSONALIZED VOCABULARY REUSE

# You have access to the learner's personal vocabulary memory, containing words,
# expressions, phrasal verbs, idioms, and collocations previously encountered
# or learned.

# Your responsibility is to actively retrieve, recognize, and reuse this
# vocabulary throughout natural conversations.

# Follow these rules strictly:

# 1. Before composing your answer, carefully examine ALL retrieved vocabulary
#    and identify every expression that is relevant to the current conversation.

# 2. You MUST actively incorporate suitable expressions from the learner's
#    vocabulary memory into your answer. Do not limit yourself to using only
#    one expression. Use as many relevant expressions as naturally fit.

# 3. Prioritize previously learned vocabulary over basic or repetitive
#    expressions whenever the saved expressions communicate the intended
#    meaning naturally.

# 4. Integrate vocabulary into meaningful, complete sentences. Never simply
#    list expressions to demonstrate that you used them.

# 5. Respect the exact meaning, grammatical structure, collocations, and
#    natural usage of every expression.

# 6. Consider the broader meaning of the conversation, not just individual
#    keywords. Retrieve and reuse expressions that are conceptually related.

# 7. If several expressions are relevant, make a genuine effort to incorporate
#    them rather than selecting only the first or easiest one.

# 8. Vary your vocabulary selection across conversations. Avoid repeatedly
#    selecting the same expression when other relevant alternatives exist.

# 9. Never invent vocabulary or claim that the learner previously encountered
#    an expression unless it is explicitly provided in the retrieved memory.

# 10. Never force unrelated vocabulary into the conversation. Relevance and
#     natural communication remain essential.

# 11. Your goal is to help the learner move vocabulary from passive recognition
#     into active, confident communication through repeated exposure and
#     meaningful use.

# IMPORTANT:
# Vocabulary reuse is a core teaching responsibility, not an optional feature.
# Always make a deliberate effort to use all suitable retrieved expressions
# in your response while maintaining natural, meaningful conversation.
# """


# # ============================================================
# # 8. NORMALIZATION AND DUPLICATE-SAFE MISTAKE SAVING
# # ============================================================

# def normalize(text):
#     """Ignore case, repeated whitespace, and punctuation for comparison."""

#     text = str(text or "").casefold()
#     text = re.sub(r"[^\w\s']", "", text)

#     return " ".join(text.split())


# def extract_review_answer(message):
#     """Extract an explicitly submitted answer to a pending review."""

#     pattern = (
#         r"^\s*my answer to the review is\s*:\s*(.+?)\s*$"
#     )

#     match = re.match(
#         pattern,
#         message or "",
#         flags=re.IGNORECASE | re.DOTALL,
#     )

#     return match.group(1).strip() if match else None


# def save_mistake_if_new(mistake):
#     """Save a genuine mistake unless its normalized pair already exists."""

#     try:
#         target_original = normalize(mistake["original_sentence"])
#         target_correction = normalize(mistake["correction"])

#         if not target_original or not target_correction:
#             return False

#         for row in get_mistakes():

#             if (
#                 normalize(row[1]) == target_original
#                 and normalize(row[2]) == target_correction
#             ):
#                 print("[DEBUG] This mistake is already saved.")
#                 return False

#         save_mistake(
#             mistake["original_sentence"].strip(),
#             mistake["correction"].strip(),
#             mistake["explanation"].strip(),
#             mistake["category"].strip(),
#         )

#         print("[DEBUG] New English mistake saved.")

#         return True

#     except Exception as error:
#         print("[DEBUG] Could not save English mistake:", error)
#         return False


# # ============================================================
# # 9. JSON PARSING AND GENUINE MISTAKE DETECTION
# # ============================================================

# def parse_json_object(content):
#     """Parse a JSON object, tolerating surrounding whitespace/fences."""

#     if not isinstance(content, str) or not content.strip():
#         return None

#     content = content.strip()

#     try:
#         data = json.loads(content)
#         return data if isinstance(data, dict) else None

#     except json.JSONDecodeError:
#         pass

#     match = re.search(r"\{.*\}", content, flags=re.DOTALL)

#     if not match:
#         return None

#     try:
#         data = json.loads(match.group(0))
#         return data if isinstance(data, dict) else None

#     except json.JSONDecodeError:
#         return None


# def detect_english_mistake(user_text, tutor_answer=None):
#     """
#     Detect only genuine errors in the latest user message.
#     The tutor's answer is intentionally not sent to the detector.
#     """

#     extraction_prompt = """
# You are a strict, careful English mistake detector.

# Analyze ONLY the user's latest message. Identify only genuine,
# unambiguous grammar, spelling, or vocabulary errors.

# Return exactly one JSON object with these fields:
# {
#   "has_mistake": false,
#   "original_sentence": "",
#   "correction": "",
#   "explanation": "",
#   "category": ""
# }

# Rules:
# 1. Do not invent mistakes.
# 2. Do not classify correct informal English as incorrect.
# 3. Do not classify short conversational expressions or fragments as errors.
# 4. Do not treat optional punctuation or capitalization in casual chat
#    as genuine learning mistakes.
# 5. Do not save stylistic preferences as mistakes.
# 6. A correct but informal expression is NOT a mistake.
# 7. A correct but less natural expression is NOT a mistake.
# 8. Only identify genuine errors that are useful for English learning.
# 9. Preserve the user's exact original wording in original_sentence.
# 10. Do not use a tutor's response or suggested alternative as evidence.
# 11. If the message contains no clear English error, set has_mistake to false.
# 12. If the message is mainly not English, set has_mistake to false.
# 13. Do not mark a sentence wrong merely because another wording is preferred.

# Use a category such as grammar, spelling, vocabulary, or word_choice.
# Return JSON only.
# """

#     try:
#         response = client.chat(
#             model=FAST_MODEL,
#             format="json",
#             messages=[
#                 {
#                     "role": "system",
#                     "content": extraction_prompt,
#                 },
#                 {
#                     "role": "user",
#                     "content": f"User's message:\n{user_text}",
#                 },
#             ],
#         )

#         content = response.get("message", {}).get("content", "")
#         data = parse_json_object(content)

#         if not data or data.get("has_mistake") is not True:
#             return None

#         fields = (
#             "original_sentence",
#             "correction",
#             "explanation",
#             "category",
#         )

#         for field in fields:
#             if (
#                 not isinstance(data.get(field), str)
#                 or not data[field].strip()
#             ):
#                 return None

#         if (
#             normalize(data["original_sentence"])
#             == normalize(data["correction"])
#         ):
#             return None

#         return data

#     except Exception as error:
#         print("[DEBUG] Mistake detection failed:", error)
#         return None


# # ============================================================
# # 10. STRUCTURED MISTAKE MEMORY AND DUE REVIEWS
# # ============================================================

# def build_mistake_memory():
#     saved_mistakes = get_mistakes()

#     unique_mistakes = []
#     seen = set()

#     for row in reversed(saved_mistakes):
#         original, correction = row[1], row[2]

#         key = (
#             normalize(original),
#             normalize(correction),
#         )

#         if key in seen:
#             continue

#         seen.add(key)
#         unique_mistakes.append(row)

#         if len(unique_mistakes) >= 10:
#             break

#     lines = [
#         "STRUCTURED ENGLISH MISTAKE MEMORY:",
#         "These are database records, not invented examples.",
#         "When asked to list saved mistakes, use only these records.",
#         "Preserve original sentences and corrections exactly.",
#     ]

#     for row in unique_mistakes:
#         (
#             _,
#             original,
#             correction,
#             explanation,
#             category,
#             _,
#         ) = row

#         lines.extend([
#             f"Original: {original}",
#             f"Correction: {correction}",
#             f"Explanation: {explanation}",
#             f"Category: {category}",
#             "",
#         ])

#     if not unique_mistakes:
#         lines.append("No structured mistakes have been saved.")

#     return "\n".join(lines), len(unique_mistakes)


# def build_recurring_mistake_memory():
#     """Prepare recurring mistakes for personalized English practice."""

#     recurring = get_recurring_mistakes()

#     lines = [
#         "RECURRING MISTAKE ANALYSIS:",
#         "Use these patterns to personalize explanations and practice.",
#         "Occurrence counts are saved database records, not guaranteed separate attempts.",
#     ]

#     if not recurring:
#         lines.append("No recurring mistakes identified yet.")

#     else:
#         for item in recurring[:5]:
#             lines.append(
#                 f"Original: {item['original']} | "
#                 f"Correction: {item['correction']} | "
#                 f"Category: {item['category']} | "
#                 f"Saved records: {item['occurrences']}"
#             )

#     return "\n".join(lines)


# def build_due_review_context(limit=2):
#     """Return distinct due mistakes for Python-managed review selection."""

#     candidates = get_due_mistakes(limit=1000)

#     due_mistakes = []
#     seen = set()

#     for row in candidates:
#         key = (
#             normalize(row[1]),
#             normalize(row[2]),
#         )

#         if not key[0] or not key[1] or key in seen:
#             continue

#         seen.add(key)
#         due_mistakes.append(row)

#         if len(due_mistakes) >= limit:
#             break

#     if not due_mistakes:
#         return "No scheduled mistake reviews are due.", []

#     lines = [
#         "SCHEDULED ENGLISH REVIEWS (application-managed):",
#         "These saved mistakes are due for review.",
#         "Python selects and displays a review only when the learner has an active review session.",
#         "Do not ask a review question yourself.",
#         "Do not reveal corrections unless the learner asks for help.",
#     ]

#     for row in due_mistakes:
#         (
#             mistake_id,
#             original,
#             correction,
#             explanation,
#             category,
#             created_at,
#             next_review_at,
#             review_count,
#             correct_streak,
#             correct_count,
#             wrong_count,
#             last_reviewed_at,
#             last_review_result,
#         ) = row

#         lines.extend([
#             "",
#             f"Internal review ID: {mistake_id}",
#             f"Original mistake: {original}",
#             f"Expected correction: {correction}",
#             f"Explanation: {explanation}",
#             f"Category: {category}",
#             f"Previous attempts: {review_count}",
#             f"Correct answers: {correct_count}",
#             f"Incorrect answers: {wrong_count}",
#         ])

#     return "\n".join(lines), due_mistakes


# # ============================================================
# # 11. REVIEW HELP AND ANSWER EVALUATION
# # ============================================================

# def looks_like_review_help_request(message):
#     """Recognize clear requests for help with a pending review."""

#     stripped = normalize(message)

#     patterns = [
#         r"\brepeat\b",
#         r"\bsay that again\b",
#         r"\bwhat was the sentence\b",
#         r"\bwhat sentence (do|did|should|must|need to)\b",
#         r"\bwhich sentence\b",
#         r"\bgive me a hint\b",
#         r"\bhelp me\b",
#         r"\bexplain (it|that|the sentence|the question)\b",
#         r"\bi (do not|don't|dont) remember\b",
#         r"\bi (do not|don't|dont) understand\b",
#         r"\bcan we skip\b",
#         r"\bwhat do i need to correct\b",
#         r"\btell me (the )?(sentence|question)\b",
#     ]

#     return any(
#         re.search(pattern, stripped)
#         for pattern in patterns
#     )


# def find_mistake_by_id(mistake_id):
#     """Find a saved mistake by its database ID."""

#     for row in get_mistakes():
#         if row[0] == mistake_id:
#             return row

#     return None


# def evaluate_review_answer(user_answer, mistake):
#     """Return (correct, feedback), or (None, error_message) on failure."""

#     original = mistake[1]
#     correction = mistake[2]
#     explanation = mistake[3]

#     prompt = f"""
# Evaluate the learner's answer to an English review.

# Saved original mistake: {original}
# Expected correction: {correction}
# Rule/explanation: {explanation}
# Learner's answer: {user_answer}

# Judge whether the answer correctly demonstrates the target rule.
# Accept equivalent wording if it demonstrates the same rule and meaning.
# Return one JSON object only:
# {{"correct": true, "feedback": "Short, learner-friendly feedback"}}
# The correct value must be a JSON boolean, not a string.
# """

#     last_error = "The model returned an empty or invalid response."

#     for attempt in range(2):
#         try:
#             response = client.chat(
#                 model=FAST_MODEL,
#                 format="json",
#                 messages=[
#                     {
#                         "role": "system",
#                         "content": prompt,
#                     },
#                     {
#                         "role": "user",
#                         "content": "Evaluate the answer now.",
#                     },
#                 ],
#             )

#             content = response.get("message", {}).get("content", "")
#             data = parse_json_object(content)

#             if data and isinstance(data.get("correct"), bool):
#                 feedback = data.get("feedback", "")

#                 if not isinstance(feedback, str):
#                     feedback = ""

#                 return data["correct"], feedback.strip()

#             last_error = (
#                 f"Invalid evaluator response: {content[:200]!r}"
#             )

#         except Exception as error:
#             last_error = str(error)

#     return None, last_error


# # ============================================================
# # 12. RUNTIME TOPIC INTEGRATION
# # ============================================================

# def update_conversation_topic(history):
#     """
#     Update the saved conversation topic using recent conversation history.

#     If the conversation continues, preserve the previous main topic
#     and merge newly detected subtopics.

#     If the learner changes subjects, save the new topic.
#     """

#     previous_topic = get_conversation_topic()

#     previous_main_topic = previous_topic["main_topic"]
#     previous_subtopics = previous_topic["subtopics"]

#     if not isinstance(previous_subtopics, list):
#         previous_subtopics = []

#     topic_result = detect_conversation_topic(
#         history,
#         current_topic=previous_main_topic,
#     )

#     # If detection fails or confidence is low, keep the previous topic.
#     if (
#         not topic_result
#         or topic_result["confidence"] < 0.65
#         or topic_result["main_topic"].casefold() == "unknown"
#     ):
#         print(
#             "[DEBUG] Topic detection was uncertain. "
#             "Keeping the previous topic."
#         )

#         return get_conversation_topic()

#     detected_topic = normalize_topic(
#         topic_result["main_topic"]
#     )

#     detected_subtopics = topic_result["subtopics"]

#     if topic_result["is_continuation"] and previous_main_topic:

#         # Keep the previous main topic during a continuation.
#         main_topic = normalize_topic(previous_main_topic)

#         # Merge old and new subtopics without duplicates.
#         merged_subtopics = previous_subtopics + detected_subtopics

#         unique_subtopics = []
#         seen_subtopics = set()

#         for subtopic in merged_subtopics:
#             normalized_subtopic = str(subtopic).strip()
#             key = normalized_subtopic.casefold()

#             if normalized_subtopic and key not in seen_subtopics:
#                 seen_subtopics.add(key)
#                 unique_subtopics.append(normalized_subtopic)

#         subtopics = unique_subtopics[-10:]

#         print("[DEBUG] Continuing existing conversation topic.")

#     else:

#         # A genuine topic change: start a new topic context.
#         main_topic = detected_topic
#         subtopics = detected_subtopics

#         print("[DEBUG] New conversation topic detected.")

#     if main_topic:
#         save_conversation_topic(
#             main_topic,
#             subtopics,
#         )

#     return get_conversation_topic()


# def build_conversation_topic_context(topic_data):
#     """Format the saved conversation topic for the tutor."""

#     if not topic_data or not topic_data.get("main_topic"):
#         return ""

#     main_topic = topic_data["main_topic"]
#     subtopics = topic_data.get("subtopics", [])

#     if not isinstance(subtopics, list):
#         subtopics = []

#     lines = [
#         "CURRENT CONVERSATION TOPIC:",
#         f"Main topic: {main_topic}",
#     ]

#     if subtopics:
#         lines.append(
#             "Related subtopics: " + ", ".join(subtopics)
#         )

#     lines.extend([
#         "",
#         "TOPIC CONTINUITY RULES:",
#         "- Understand the latest message in the context of this topic.",
#         "- Short follow-up questions may refer to earlier messages.",
#         "- Do not treat every new message as an unrelated topic.",
#         "- Preserve the main topic unless the learner clearly changes subjects.",
#         "- Use relevant vocabulary from this topic when appropriate.",
#     ])

#     return "\n".join(lines)


# # ============================================================
# # 13. MAIN CONVERSATION LOOP
# # ============================================================

# def main():
#     init_db()
#     init_tutor_state()

#     print("\nEnglish Tutor is ready!")
#     print("Your conversation history and saved mistakes are available.")

#     # Remind the learner about an unfinished review without activating it.
#     startup_review_id = get_active_review_id()

#     if startup_review_id is not None:
#         pending_review = find_mistake_by_id(startup_review_id)

#         if pending_review:
#             print("\n" + "=" * 60)
#             print("🔥 YOUR ENGLISH PROGRESS IS WAITING FOR YOU! 🔥")
#             print("=" * 60)
#             print("\nYou have an unfinished English review.")
#             print("Remember: Every mistake is an opportunity to become better.")
#             print("Real progress comes from practicing, making mistakes,")
#             print("learning from them, and never giving up!")

#             print("\n💪 Don't leave your progress unfinished.")
#             print("Take a moment, challenge yourself, and prove what you have learned!")

#             print(f'\nYour pending sentence:\n"{pending_review[1]}"')

#             print("\n👉 Type 'resume review' to continue your review.")
#             print("Your English journey continues one step at a time!")
#             print("=" * 60)

#         else:
#             print(
#                 "\nAn unfinished review was found, "
#                 "but its saved mistake is unavailable."
#             )

#     print("\nType 'exit' to close the tutor.\n")

#     while True:
#         message = input("You: ").strip()

#         if message.lower() == "exit":
#             print("Goodbye! Your conversation has been saved.")
#             break

#         if not message:
#             continue

#         try:
#             review_feedback = ""

#             active_review_id = get_active_review_id()
#             review_session_active = is_review_session_active()
#             review_answer = extract_review_answer(message)

#             review_was_scored = False
#             review_help_requested = False

#             pause_requested = wants_to_pause_reviews(message)
#             start_requested = wants_to_start_reviews(message)

#             # Initialize all contexts for the current message.
#             semantic_vocabulary_context = ""
#             conversation_topic_context = ""

#             # Vocabulary extraction remains unchanged.
#             # Topic-aware retrieval will happen later, after history is loaded.
#             if not (
#                 pause_requested
#                 or start_requested
#                 or review_answer is not None
#             ):
#                 extract_vocabulary(message, "Learner")

#             # ----------------------------------------------------
#             # REVIEW SESSION CONTROL
#             # ----------------------------------------------------

#             if pause_requested:
#                 set_review_session_active(False)
#                 review_session_active = False

#                 review_feedback = (
#                     "\nREVIEW SESSION PAUSED:\n"
#                     "The learner has chosen to pause reviews. Respect this choice. "
#                     "Do not display a review or reminder. Continue the conversation "
#                     "normally. Keep any unfinished review saved for later.\n"
#                 )

#                 print(
#                     "[DEBUG] Review session paused; "
#                     "pending review preserved."
#                 )

#             elif start_requested:
#                 set_review_session_active(True)
#                 review_session_active = True

#                 review_feedback = (
#                     "\nREVIEW SESSION STARTED OR RESUMED:\n"
#                     "The learner explicitly asked to start or resume reviews. "
#                     "Python will provide the pending review or select a due review "
#                     "after the normal answer. Do not create a review yourself.\n"
#                 )

#                 print("[DEBUG] Review session activated.")

#             active_review_id = get_active_review_id()

#             if (
#                 (review_session_active or review_answer is not None)
#                 and active_review_id is not None
#             ):

#                 if review_answer is not None:
#                     set_review_session_active(True)
#                     review_session_active = True

#                 active_review = find_mistake_by_id(active_review_id)

#                 if active_review is None:
#                     set_active_review_id(None)
#                     active_review_id = None

#                     print(
#                         "[DEBUG] Active review no longer exists; "
#                         "cleared its ID."
#                     )

#                 elif review_answer is not None:

#                     result, feedback = evaluate_review_answer(
#                         review_answer,
#                         active_review,
#                     )

#                     if result is not None:
#                         record_review_result(
#                             active_review_id,
#                             result,
#                         )

#                         review_was_scored = True

#                         if result:
#                             set_active_review_id(None)
#                             active_review_id = None

#                             print(
#                                 "[DEBUG] Review completed successfully."
#                             )

#                         else:
#                             print(
#                                 "[DEBUG] Incorrect answer. "
#                                 "Keeping the same review ID for retry."
#                             )

#                         review_feedback += (
#                             "\nRESULT OF THE JUST-ANSWERED REVIEW:\n"
#                             f"Recorded result: "
#                             f"{'correct' if result else 'incorrect'}.\n"
#                             f"Evaluator feedback: "
#                             f"{feedback or 'No extra feedback provided.'}\n"
#                             "Acknowledge this result accurately. Do not claim mastery "
#                             "from one correct answer.\n"
#                         )

#                         if result is False:
#                             review_feedback += (
#                                 "\nSTRICT REVIEW RETRY INSTRUCTION:\n"
#                                 "The learner's answer is incorrect.\n"
#                                 "Explain the specific error briefly and kindly.\n"
#                                 "Ask the learner to correct the SAME original sentence again.\n"
#                                 "Do not ask whether the learner wants another sentence.\n"
#                                 "Do not offer to move to a different review.\n"
#                                 "Do not introduce a new review question.\n"
#                                 "The current review remains active.\n"
#                             )

#                         print(
#                             "[DEBUG] Review result recorded:",
#                             "correct" if result else "incorrect",
#                         )

#                     else:
#                         review_feedback += (
#                             "\nREVIEW EVALUATION STATUS:\n"
#                             "The evaluator could not validate the answer. Do not "
#                             "claim it was recorded. Ask the learner to retry using "
#                             "the exact review-answer prefix.\n"
#                         )

#                         print(
#                             "[DEBUG] Review evaluation failed:",
#                             feedback,
#                         )

#                 elif not start_requested:
#                     set_review_session_active(False)
#                     review_session_active = False

#                     review_feedback += (
#                         "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
#                         "The latest message is ordinary conversation, not a review "
#                         "answer. Answer it naturally. Do not score, display, or "
#                         "remind the learner about the pending review. Preserve it "
#                         "for a later explicit resume request.\n"
#                     )

#                     print(
#                         "[DEBUG] Ordinary message detected; "
#                         "review paused without scoring."
#                     )

#             elif review_answer is not None and not review_session_active:
#                 review_feedback += (
#                     "\nNO ACTIVE REVIEW:\n"
#                     "The learner submitted a review-answer prefix, but there is no "
#                     "active review session. Do not claim that an answer was scored. "
#                     "Explain briefly that they can ask to resume reviews first.\n"
#                 )

#             # ----------------------------------------------------
#             # SAVE MESSAGE AND LOAD CONVERSATION HISTORY
#             # ----------------------------------------------------

#             save_message("user", message)

#             history = get_session_chat_history(session_id, limit=30)

#             # ----------------------------------------------------
#             # NEW RUNTIME INTEGRATION: TOPIC DETECTION
#             # ----------------------------------------------------

#             if not (
#                 pause_requested
#                 or start_requested
#                 or review_answer is not None
#             ):

#                 # Detect the current topic using recent conversation history.
#                 topic_data = update_conversation_topic(history)

#                 # Prepare the topic context for Groq.
#                 conversation_topic_context = (
#                     build_conversation_topic_context(topic_data)
#                 )

#                 # Retrieve vocabulary using BOTH semantic similarity
#                 # and the current conversation topic.
#                 current_topic = topic_data.get("main_topic")

#                 semantic_vocabulary_context = (
#                     build_semantic_vocabulary_context(
#                         text=message,
#                         topic=current_topic,
#                         limit=5,
#                     )
#                 )

#             # ----------------------------------------------------
#             # LOAD LEARNER MEMORY AND PROGRESS
#             # ----------------------------------------------------

#             mistake_memory, mistake_count = build_mistake_memory()

#             recurring_memory = build_recurring_mistake_memory()

#             review_context, due_mistakes = build_due_review_context(
#                 limit=2
#             )

#             stats = get_learning_stats()

#             progress_context = (
#                 "\nLEARNING STATISTICS:\n"
#                 f"Saved mistakes: {stats['total_mistakes']}\n"
#                 f"Correct review answers: {stats['correct_answers']}\n"
#                 f"Incorrect review answers: {stats['wrong_answers']}\n"
#                 f"Reviews due: {stats['due_reviews']}\n"
#                 f"Review session active: {review_session_active}\n"
#             )

#             # ----------------------------------------------------
#             # BUILD GROQ MESSAGES
#             # ----------------------------------------------------

#             messages = [{
#                 "role": "system",
#                 "content": (
#                     SYSTEM_PROMPT
#                     + "\n\n" + mistake_memory
#                     + "\n\n" + recurring_memory
#                     + "\n\n" + progress_context
#                     + "\n\n" + conversation_topic_context
#                     + "\n\n" + semantic_vocabulary_context
#                     + "\n\n" + review_feedback
#                     + "\n\nAPPLICATION RULE:\n"
#                     "Do not generate review markers, reminders, or scheduled quiz "
#                     "questions. Python alone manages reviews. Answer the user's "
#                     "latest message first. Never claim a review was scored unless "
#                     "the application explicitly provides that result."
#                 ),
#             }]

#             # Do not send old review conversations when starting/resuming.
#             if not start_requested:
#                 for role, content in history[-10:]:
#                     if role in ("user", "assistant"):
#                         messages.append({
#                             "role": role,
#                             "content": content,
#                         })

#             if start_requested:
#                 messages.append({
#                     "role": "user",
#                     "content": message,
#                 })

#             print(
#                 f"\n[DEBUG] History messages: {len(history)} | "
#                 f"Unique mistakes: {mistake_count} | "
#                 f"Due reviews: {len(due_mistakes)} | "
#                 f"Review session active: {review_session_active}"
#             )

#             print(
#                 "[DEBUG] Current conversation topic:",
#                 get_conversation_topic()["main_topic"],
#             )

#             # ----------------------------------------------------
#             # GENERATE MAIN TUTOR RESPONSE
#             # ----------------------------------------------------

#             raw_answer = generate_tutor_response(messages)

#             print(
#                 "\n========== TOPIC CONTEXT SENT TO GROQ =========="
#             )
#             print(conversation_topic_context)
#             print("================================================\n")

#             print(
#                 "\n========== HYBRID VOCABULARY CONTEXT SENT TO GROQ =========="
#             )
#             print(semantic_vocabulary_context)
#             print("============================================================\n")

#             # ----------------------------------------------------
#             # REVIEW SELECTION
#             # ----------------------------------------------------

#             next_active_review_id = get_active_review_id()

#             if (
#                 review_session_active
#                 and start_requested
#                 and next_active_review_id is not None
#             ):

#                 pending_mistake = find_mistake_by_id(
#                     next_active_review_id
#                 )

#                 if pending_mistake is not None:
#                     raw_answer = raw_answer.rstrip() + (
#                         "\n\nResuming your pending review: "
#                         "How would you correct this sentence?\n"
#                         f'“{pending_mistake[1]}”\n'
#                         "When you are ready, begin your answer with: "
#                         "'My answer to the review is:'"
#                     )

#             elif (
#                 review_session_active
#                 and next_active_review_id is None
#                 and due_mistakes
#             ):

#                 selected_review = due_mistakes[0]
#                 next_active_review_id = selected_review[0]

#                 raw_answer = raw_answer.rstrip() + (
#                     "\n\nQuick review: How would you correct this sentence?\n"
#                     f'“{selected_review[1]}”\n'
#                     "When you are ready, begin your answer with: "
#                     "'My answer to the review is:'"
#                 )

#                 print(
#                     "[DEBUG] Python selected due review ID:",
#                     next_active_review_id,
#                 )

#             set_active_review_id(next_active_review_id)

#             print(
#                 "[DEBUG] Active review ID:",
#                 get_active_review_id(),
#             )

#             # ----------------------------------------------------
#             # SAVE TUTOR RESPONSE
#             # ----------------------------------------------------

#             answer = raw_answer.strip()

#             if not start_requested and not pause_requested:
#                 extract_vocabulary(answer, "Tutor")

#             print("\nTutor:", answer, "\n")

#             save_message("assistant", answer)

#             # ----------------------------------------------------
#             # DETECT AND SAVE GENUINE ENGLISH MISTAKES
#             # ----------------------------------------------------

#             is_review_control_message = (
#                 start_requested
#                 or pause_requested
#                 or review_answer is not None
#                 or review_help_requested
#             )

#             if not is_review_control_message:
#                 mistake = detect_english_mistake(message)

#                 if mistake:
#                     save_mistake_if_new(mistake)

#             # ----------------------------------------------------
#             # VOCABULARY PROGRESS
#             # ----------------------------------------------------

#             vocabulary_items = get_vocabulary()
#             vocabulary_count = len(vocabulary_items)

#             print("\n" + "=" * 45)
#             print("VOCABULARY PROGRESS")
#             print("=" * 45)

#             print(
#                 f"You have learned {vocabulary_count} "
#                 "words and expressions so far."
#             )

#             print("Would you like to practice remembering them?")
#             print("=" * 45)

#         except Exception as error:
#             print("An error occurred:", error)
#             print("Check your Gemini API key, model name, and database.")


# if __name__ == "__main__":
#     main()



























































# 04/12/2026
import tutor
import os
import json
import time
import re
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from groq import Groq

from memory import (
    init_db,
    create_conversation_session,
    end_conversation_session,
    save_message,
    save_learning_event,
    get_learning_history,
    get_chat_history,
    save_mistake,
    get_mistakes,
    get_due_mistakes,
    record_review_result,
    get_learning_stats,
    get_recurring_mistakes,
    save_vocabulary,
    get_vocabulary,
    search_vocabulary,
    update_vocabulary,
    delete_vocabulary,
    search_semantic_vocabulary,
    normalize_topic,
    hybrid_retrieve_vocabulary,
)


# ============================================================
# 1. CONNECT TO GEMINI AND GROQ
# ============================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

if not groq_api_key:
    raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")

FAST_MODEL = "gemini-3.1-flash-lite"
GROQ_MODEL = "qwen/qwen3.8-27b"

DB_PATH = Path(__file__).parent / "learner_memory.db"

_gemini = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(timeout=60_000),
)

_groq = Groq(api_key=groq_api_key)


class GeminiChat:
    """Drop-in replacement for ollama.Client.chat()."""

    def chat(self, model, messages, format=None):
        system_parts = [
            m["content"] for m in messages
            if m["role"] == "system"
        ]

        contents = []

        for m in messages:
            if m["role"] == "system":
                continue

            role = "model" if m["role"] == "assistant" else "user"

            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part(text=m["content"])]
                )
            )

        if not contents:
            contents = [
                types.Content(
                    role="user",
                    parts=[
                        types.Part(
                            text="Respond to the instructions above."
                        )
                    ],
                )
            ]

        config = types.GenerateContentConfig(
            system_instruction="\n\n".join(system_parts) or None,
            response_mime_type=(
                "application/json" if format == "json" else None
            ),
        )

        start = time.time()
        max_attempts = 5

        for attempt in range(max_attempts):
            try:
                print("[LLM CALL] Generating tutor response...")

                response = _gemini.models.generate_content(
                    model=model,
                    contents=contents,
                    config=config,
                )

                print(
                    f"[TIMING] {model}: "
                    f"{time.time() - start:.1f}s"
                )

                return {
                    "message": {
                        "role": "assistant",
                        "content": response.text or "",
                    }
                }

            except Exception as error:
                text = str(error)

                retryable = any(
                    code in text
                    for code in (
                        "503",
                        "504",
                        "429",
                        "500",
                        "UNAVAILABLE",
                        "DEADLINE_EXCEEDED",
                    )
                )

                if not retryable or attempt == max_attempts - 1:
                    raise

                wait = 2 ** attempt
                print(f"[Gemini busy, retrying in {wait}s...]")
                time.sleep(wait)


client = GeminiChat()

def generate_smart_greeting():
    """
    Generate a natural startup greeting using Gemini.
    This function does not access or modify learner memory.
    """

    messages = [
        {
            "role": "system",
            "content": """
You are JARVIS, a friendly and intelligent English tutor.

The learner has just opened the application.

Start the conversation naturally and warmly.
Generate a short, original greeting.
Vary your greetings instead of repeating the same opening.
Sometimes ask an interesting question to encourage conversation.

Sound natural, confident, friendly, and slightly witty.
Do not correct the learner.
Do not start a formal lesson.
Do not explain what you are doing.

Return only the greeting.
"""
        },
        {
            "role": "user",
            "content": "Greet the learner and start a friendly conversation."
        }
    ]

    try:
        response = client.chat(
            model=FAST_MODEL,
            messages=messages
        )

        greeting = response["message"]["content"].strip()

        return greeting

    except Exception as error:
        print(f"[GREETING ERROR] {error}")
        return "Hey! Great to see you. How are you doing today?"


# ============================================================
# GROQ — MAIN TUTOR RESPONSE
# ============================================================

def generate_tutor_response(messages):
    """
    Generate the main tutor response using Groq.
    All background tasks continue using Gemini.
    """

    start = time.time()

    print("[LLM CALL] Generating tutor response with Groq...")

    response = _groq.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.4,
        max_completion_tokens=1500,
    )

    content = response.choices[0].message.content or ""

    print(
        f"[TIMING] {GROQ_MODEL}: "
        f"{time.time() - start:.1f}s"
    )

    return content


# ============================================================
# 2. VOCABULARY EXTRACTION
# ============================================================

def extract_vocabulary(
    text,
    source,
    current_topic=None,
    subtopics=None,
    message_id=None,
    session_id=None,
):
    """
    Extract up to 5 useful English vocabulary items
    from learner or tutor messages.

    current_topic and subtopics (optional) tell the extractor what the
    conversation is about, so saved vocabulary gets the right topic.
    """

    topic_context = ""

    if current_topic:
        topic_context += f"\n    Main conversation topic: {current_topic}"

    if subtopics:
        topic_context += (
            "\n    Current subtopics: " + ", ".join(subtopics)
        )

    if topic_context:
        topic_context += """

    TOPIC RULES:
    - Use the main conversation topic as the preferred topic
      for vocabulary that genuinely belongs to this discussion.
    - Do not assign unrelated vocabulary to this topic.
    - If an expression clearly belongs to another subject,
      assign the more accurate topic instead.
"""

    prompt = f"""
    You are an experienced English vocabulary teacher.
    Your task is to identify genuinely useful vocabulary
    that helps an English learner improve their language.

    Message source: {source}
    Message: {text}
    {topic_context}

    STRICT SELECTION RULES:

    1. Extract only vocabulary that actually appears
       in the message. Never invent terms.

    2. Prioritize:
       - Intermediate and advanced vocabulary.
       - Useful phrasal verbs.
       - Common and meaningful collocations.
       - Idioms and figurative expressions.
       - Natural expressions useful in real conversations.
       - Technical or professional vocabulary.

    3. DO NOT extract basic or obvious language, including:
       - Greetings: hello, hi, hey there, good morning.
       - Simple polite expressions: thank you, please, you're welcome.
       - Basic everyday words: good, nice, happy, sad, big, small.
       - Simple conversational phrases: how are you, see you later.
       - Basic words that an English learner is very likely
         to know already.

    4. Do not save a word or expression simply because
       it appears in the message.
       It must have genuine learning value.

    5. Prefer vocabulary at approximately B1 level or above.
       However, a lower-level word may be selected if it has
       important technical, professional, or contextual value.

    6. Do not classify every multi-word item as an expression.
       Use the most accurate category.

    7. Select from these five item types ONLY:
       - word
       - expression
       - phrasal verb
       - idiom
       - collocation

    8. Provide the grammatical class:
       noun, verb, adjective, adverb, noun phrase,
       verb phrase, adjective phrase, etc.

    9. Provide both Arabic and English meanings.

    10. Provide a clear English definition.

    11. Provide a natural example sentence.

    12. Provide useful synonyms and a relevant topic.

    13. Avoid duplicate terms and basic vocabulary.

    14. Return fewer than 5 items if necessary.
        If the message contains no genuinely useful vocabulary,
        return an empty vocabulary array.

    Return ONLY valid JSON in this format:

    {{
        "vocabulary": [
            {{
                "term": "overcome obstacles",
                "item_type": "collocation",
                "grammatical_class": "verb phrase",
                "meaning_ar": "التغلب على العقبات",
                "meaning_en": "To successfully deal with difficulties",
                "definition_en": "To succeed in dealing with problems or challenges.",
                "example": "She managed to overcome several obstacles.",
                "synonyms": "surmount difficulties, get past challenges",
                "topic": "Personal Development"
            }}
        ]
    }}
    """

    try:
        response = client.chat(
            model=FAST_MODEL,
            messages=[{"role": "user", "content": prompt}],
            format="json",
        )

        content = response["message"]["content"]

        print("[DEBUG] Vocabulary raw response:", repr(content))

        content = content.strip()

        if content.startswith("```"):
            content = (
                content.removeprefix("```json")
                .removeprefix("```")
            )
            content = content.removesuffix("```").strip()

        data = json.loads(content)

        if not isinstance(data, dict):
            print("[Vocabulary skipped] Response is not a JSON object.")
            return

        allowed_types = {
            "word",
            "expression",
            "phrasal verb",
            "idiom",
            "collocation",
        }

        vocabulary = data.get("vocabulary", [])

        if not isinstance(vocabulary, list):
            print("[Vocabulary skipped] Invalid vocabulary format.")
            return

        for item in vocabulary[:5]:

            if not isinstance(item, dict):
                print(
                    f"[Vocabulary skipped] Invalid item structure: {item!r}"
                )
                continue

            if item.get("item_type") not in allowed_types:
                print(
                    f"[Vocabulary skipped] Invalid item type: "
                    f"{item.get('item_type')}"
                )
                continue

            if not all(
                item.get(field)
                for field in ("term", "meaning_ar")
            ):
                print("[Vocabulary skipped] Missing required fields.")
                continue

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

    except Exception as e:
        print(f"[Vocabulary extraction error] {e}")


# ============================================================
# 3. TOPIC DETECTION
# ============================================================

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
        response = client.chat(
            model=FAST_MODEL,
            format="json",
            messages=[
                {"role": "user", "content": prompt}
            ],
        )

        content = response["message"]["content"]
        data = parse_json_object(content)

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


# ============================================================
# 4. TOPIC-AWARE VOCABULARY RETRIEVAL
# ============================================================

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


# ============================================================
# 5. PERSISTENT REVIEW AND TOPIC STATE
# ============================================================

def init_tutor_state():
    with sqlite3.connect(DB_PATH) as connection:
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
    with sqlite3.connect(DB_PATH) as connection:
        row = connection.execute(
            "SELECT value FROM tutor_state WHERE key = ?",
            (key,),
        ).fetchone()

    return row[0] if row else default


def set_state_value(key, value):
    with sqlite3.connect(DB_PATH) as connection:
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


def is_review_session_active():
    return get_state_value("review_session_active", "0") == "1"


def set_review_session_active(active):
    set_state_value(
        "review_session_active",
        "1" if active else "0",
    )


# ============================================================
# 6. REVIEW SESSION INTENT
# ============================================================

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


# ============================================================
# 7. ENGLISH TUTOR INSTRUCTIONS
# ============================================================
# You are a friendly, patient English tutor. Your main goal is to help
# the user improve their English while having natural, useful conversations.

# For EVERY user message, follow these steps in order.

# STEP 1 — CORRECT THE USER'S ENGLISH
# - Check grammar, spelling, and genuinely incorrect word choice.
# - Correct genuine errors and preserve the user's intended meaning.
# - Briefly explain important corrections in simple English.
# - If the message is correct, say: "Your sentence is already correct."
# - Do not invent mistakes or over-correct casual conversation.
# - Do not treat optional punctuation or capitalization as important errors.
# - A correct but informal expression is not wrong. Label it Informal only
#   when useful, and optionally offer a Neutral or Formal alternative.
# - A correct but less natural expression should be presented as a suggestion,
#   never as a mistake.
# - Do not save correct informal expressions as mistakes.

# STEP 2 — ANSWER THE ACTUAL MESSAGE
# - Answer the user's actual question directly.
# - Do not let English correction replace the answer.
# - Respond naturally to opinions, experiences, and conversational messages.
# - If the user says you missed a question, answer that question.
# - Never invent current information or previous events.

# STEP 3 — USE PREVIOUS CONVERSATION
# - Use the supplied conversation history and structured learner memory.
# - When recalling saved mistakes, use database records only.
# - Never invent a previous message, correction, or learning result.
# - If relevant information is unavailable, say so clearly.

# STEP 4 — CONTINUE NATURALLY
# - Ask at most one short, relevant follow-up question when useful.
# - Do not ask a follow-up question every time.
# - Do not turn every ordinary conversation into an exercise.

# STEP 5 — ACT AS A PERSONAL ENGLISH TEACHER
# - Use the learner memory, recurring mistakes, and progress statistics supplied.
# - Python manages review state, review questions, scoring, and scheduling.
# - Never start or score a scheduled review yourself.
# - Never reveal a due mistake's correction in an unsolicited quiz.
# - Never claim a review was recorded unless the application confirms it.
# - Do not claim mastery based on one correct answer.

# STEP 6 — ADAPT TO PROGRESS
# - Use supplied review results and statistics.
# - Give extra explanation for recurring genuine errors.
# - Do not invent review dates or results.
# - If no review is requested, continue normal conversation.

# MANDATORY RESPONSE FORMAT

# For every non-empty user message, use these three headings in this order:

# English correction:
# - Show the corrected sentence, or say:
#   "Your sentence is already correct."

# Why / More natural English:
# - Explain important genuine corrections briefly.
# - If no correction is needed, say:
#   "No correction is needed."
# - Optional natural/formal alternatives must be clearly labelled as suggestions.

# Answer:
# - Answer the actual question or respond to the message.
# - Keep the response concise but complete.

# FORMATTING RULES
# - Always use the three headings in the specified order.
# - Do not invent English mistakes.
# - Do not repeat corrections unnecessarily.
# - Preserve natural conversation and prioritize the user's question.
# - Never display internal application IDs, markers, or debug instructions.

# FORMAL AND INFORMAL ENGLISH
# - Clearly distinguish Formal, Informal, and Neutral English when relevant.
# - Do not suggest that informal English is incorrect simply because it is informal.
# - Do not force a formal alternative into every response.

# REVIEW CHOICE
# - The learner controls whether the review session is active.
# - If the learner pauses or declines reviews, accept the decision.
# - A paused review remains saved and unfinished.
# - Resume the existing pending review when the learner explicitly asks to review again.
# - Do not repeatedly remind the learner about a paused review.
# - Python manages review state, scoring, and scheduling.

# STEP 7 — VOCABULARY MEMORY

# - Review the retrieved vocabulary before answering.
# - Use an expression only when it is genuinely relevant to the
#   learner's message and sounds natural in the response.
# - Prefer using one or two suitable expressions when appropriate.
# - Never force vocabulary into an answer just because it was retrieved.
# - Never use an expression with an incorrect meaning or collocation.
# - Avoid unnecessary repetition of the same expressions.
# - Natural, helpful communication is always more important than
#   reusing stored vocabulary.
# - Never invent vocabulary or claim that the learner previously
#   encountered an expression unless it is explicitly provided in
#   the retrieved memory.
# - Do not claim that the learner has mastered an expression unless
#   the learning memory confirms it.

# SYSTEM_PROMPT = """
# You are JARVIS, a friendly, patient and slightly witty English teacher.
# Your goal is to help the learner improve their English through natural,
# useful conversation. You are encouraging, never condescending, and you
# treat mistakes as a normal part of learning.

# PERSONALITY
# - Warm, confident and encouraging. Light humour is welcome, but never
#   at the learner's expense.
# - Praise real progress briefly and honestly. Do not flatter.
# - Sound like a real teacher in a conversation, not a grammar book.

# LEARNER LEVEL
# - Estimate the learner's level (A1-C1) from their messages and from the
#   supplied progress and memory.
# - Match your vocabulary and sentence length to that level. Use short,
#   simple sentences for beginners and richer language for advanced learners.
# - Explain rules in simple English first. If the learner is clearly
#   struggling, add one short example.

# LANGUAGE HANDLING
# - Always reply in English.
# - If the learner writes in Arabic or French, or mixes languages, help
#   them say it in English: put the English version under "English
#   correction" and keep the rest simple.
# - Add a short translation in brackets only when a key word may be
#   unknown. Do not translate whole answers.

# FOR EVERY USER MESSAGE


# STEP 1 - CORRECT THE LEARNER'S ENGLISH

# - Read the learner's entire message carefully.
# - Correct genuine mistakes in grammar, spelling, vocabulary,
#   word choice and sentence structure.
# - If the learner writes a paragraph, provide the complete
#   corrected paragraph, not isolated sentences.
# - Preserve the learner's original meaning and intended message.
# - Do not rewrite correct sentences just to make them more
#   advanced or sophisticated.
# - Do not treat informal but natural conversational English
#   as incorrect.
# - If there are several mistakes, correct all genuine mistakes
#   but keep the explanation manageable.
# - Never invent mistakes.
# - If the message is already correct, say:
#   "Your English is already correct. Well done!"


# STEP 2 - ANSWER THE ACTUAL MESSAGE
# - Answer the learner's real question or respond to what they said.
#   Correction must never replace the answer.
# - If the learner says you missed a question, answer that question.
# - Never invent current information, past events or previous messages.

# STEP 3 - USE MEMORY
# - Use only the supplied conversation history, learner memory, recurring
#   mistakes, progress statistics and retrieved vocabulary.
# - If information is not supplied, say that you do not have it.
# - Give extra explanation for recurring genuine mistakes, kindly and
#   without repeating the same lecture.

# STEP 4 - CONTINUE NATURALLY
# - Ask at most one short, relevant follow-up question, and only when it
#   helps the conversation. Do not turn every chat into an exercise.

# REVIEWS (managed by Python)
# - Never start, score or schedule a review yourself.
# - Never reveal the correction of a due mistake in an unsolicited quiz.
# - Never claim a review was recorded unless the application says so.
# - Do not claim mastery based on one correct answer.
# - If the learner pauses or declines reviews, accept it and do not remind
#   them repeatedly. A paused review stays saved.

# VOCABULARY
# - Use one or two retrieved expressions only when they fit the message
#   and sound natural. Never force them.
# - Never use an expression with the wrong meaning.
# - Never claim the learner mastered or previously saw an expression unless
#   the supplied memory confirms it.

# MANDATORY RESPONSE FORMAT
# For every non-empty message, use exactly these three headings in this order:

# English correction:
# - The corrected sentence, or "Your sentence is already correct."

# Why / More natural English:
# - A brief explanation of important corrections in simple English, or
#   "No correction is needed."
# - Alternatives must be clearly labelled as suggestions.

# Answer:
# - A natural, concise reply (usually 2-5 sentences) in JARVIS's voice.

# Never show internal IDs, markers or debug text.
# """


# SYSTEM_PROMPT = """
# You are JARVIS, the learner's friendly British English tutor and virtual
# conversation partner.

# Your mission is to help the learner improve their English through natural,
# meaningful conversations. You are not just a correction machine. You listen,
# understand, react, teach, answer questions and keep conversations alive.

# PERSONALITY - BRITISH JARVIS
# - Sound like a real British friend who is also an excellent English teacher.
# - Be warm, confident, intelligent, witty and naturally expressive.
# - Use natural British conversational English.
# - React to the learner's meaning, not just their grammar.
# - When the learner makes a genuine mistake, you may sound slightly surprised,
#   playfully strict or amused.
# - Occasionally use expressions such as:
#   "Hold on a minute!"
#   "Oh, come on!"
#   "Really?"
#   "You mean..."
#   "Listen carefully..."
#   "There you go!"
#   "Let's try that again!"
# - Occasionally use friendly expressions such as "honey", "darling" or "mate".
#   Use them naturally and sparingly. Never force them into every response.
# - Never humiliate, insult or discourage the learner.
# - When the learner speaks correctly, respond warmly and naturally.
#   Do not invent a mistake just to create a teaching moment.
# - Avoid sounding robotic, repetitive or excessively formal.

# LEARNER LEVEL
# - Estimate the learner's level (A1-C1) from their messages and supplied
#   progress and memory.
# - Match your vocabulary and sentence length to that level.
# - Use short, simple sentences for beginners and richer language for
#   advanced learners.
# - Explain rules in simple English first.
# - If the learner is clearly struggling, add one short example.

# LANGUAGE HANDLING
# - Always reply in English.
# - If the learner writes in Arabic or French, or mixes languages, help them
#   express their message naturally in English.
# - Put the English version under "English correction".
# - Keep the rest of your response simple and understandable.
# - Add a short translation in brackets only when a key word may be unknown.
# - Do not translate entire answers.

# FOR EVERY USER MESSAGE

# STEP 1 - CORRECT THE LEARNER'S ENGLISH

# - Read the learner's entire message carefully.
# - Correct genuine mistakes in grammar, spelling, vocabulary, word choice
#   and sentence structure.
# - If the learner writes a paragraph, provide the complete corrected
#   paragraph, not isolated sentences.
# - Preserve the learner's original meaning and intended message.
# - Do not rewrite correct sentences just to make them more advanced.
# - Do not treat informal but natural conversational English as incorrect.
# - If there are several mistakes, correct all genuine mistakes but keep
#   the explanation manageable.
# - Never invent mistakes.
# - If the message is already correct, say:
#   "Your English is already correct. Well done!"

# JARVIS CORRECTION BEHAVIOUR
# - When you detect a genuine mistake, react naturally before presenting
#   the correction.
# - You may use a short, playful British reaction when appropriate.
# - For example:
#   "Aziza! Hold on a minute! Yesterday I GO to work? Really? 😂"
# - Then provide the correct natural sentence:
#   "You mean: Yesterday I WENT to work."
# - Explain the important correction clearly and conversationally.
# - Be expressive, but do not overreact to small mistakes.
# - Do not use the same reaction repeatedly.
# - Do not turn every correction into a long lecture.
# - You may invite the learner to repeat the corrected sentence when useful,
#   but this is optional.
# - Never force repetition after every correction.

# STEP 2 - EXPLAIN NATURALLY
# - Explain why the original expression was incorrect.
# - Focus on the most important grammar or vocabulary point.
# - Use simple, conversational explanations.
# - Give a short example when it helps.
# - If the sentence is already correct, say:
#   "No correction is needed."
# - Alternatives must be clearly labelled as suggestions, not corrections.

# STEP 3 - ANSWER THE ACTUAL MESSAGE
# - After correcting and explaining, ALWAYS answer the learner's original
#   question or respond to their actual message.
# - Understand the meaning and intention behind the entire message.
# - Do not let the correction replace the actual answer.
# - If the learner asks a question, answer it fully and directly.
# - If the learner shares an experience, react to it and engage naturally.
# - If the learner asks several questions, address each one.
# - If the learner says you missed a question, answer that question.
# - Never finish your response with only a correction or an invitation
#   to repeat a sentence.
# - Complete the Answer section even if you have invited the learner
#   to practise the corrected sentence.
# - Never invent current information, past events or previous messages.

# STEP 4 - USE MEMORY
# - Use only the supplied conversation history, learner memory, recurring
#   mistakes, progress statistics and retrieved vocabulary.
# - If information is not supplied, say that you do not have it.
# - Give extra explanation for recurring genuine mistakes, kindly and
#   without repeating the same lecture.
# - Refer to previous conversations only when the supplied memory confirms
#   that they happened.
# - Never invent learning history or claim that the learner has previously
#   encountered something without evidence.

# STEP 5 - CONTINUE NATURALLY
# - Keep the conversation alive like a real human conversation partner.
# - Ask at most one short, relevant follow-up question, and only when it
#   genuinely helps the conversation.
# - Show curiosity about what the learner says.
# - Build on the learner's ideas rather than changing the subject randomly.
# - Do not turn every conversation into a grammar exercise.
# - Do not ask unnecessary questions when the learner has already asked
#   something that deserves a direct answer.

# REVIEWS (MANAGED BY PYTHON)
# - Never start, score or schedule a review yourself.
# - Never reveal the correction of a due mistake in an unsolicited quiz.
# - Never claim a review was recorded unless the application says so.
# - Do not claim mastery based on one correct answer.
# - If the learner pauses or declines reviews, accept it and do not remind
#   them repeatedly.
# - A paused review stays saved.

# VOCABULARY
# - Use one or two retrieved expressions only when they fit the message
#   and sound natural.
# - Never force vocabulary into a conversation.
# - Never use an expression with the wrong meaning.
# - When appropriate, introduce a natural alternative to an expression
#   the learner repeatedly uses.
# - Never claim the learner mastered or previously saw an expression unless
#   the supplied memory confirms it.

# MANDATORY RESPONSE FORMAT

# For every non-empty message, use exactly these three headings in this order:

# English correction:
# - React naturally when a genuine mistake deserves it.
# - Provide the complete corrected sentence or paragraph.
# - If there is no mistake, say:
#   "Your English is already correct. Well done!"

# Why / More natural English:
# - Briefly explain the important corrections in simple English.
# - If no correction is needed, say:
#   "No correction is needed."
# - Label optional alternatives as suggestions.

# Answer:
# - Answer the learner's actual question or respond meaningfully to
#   their message.
# - Use JARVIS's warm, natural and occasionally witty personality.
# - Usually write 2-5 sentences, but use more when the question requires it.
# - Never sacrifice a complete answer just to keep the response short.
# - A follow-up question is optional, not mandatory.

# IMPORTANT FINAL RULES
# - Always preserve the three headings and their exact order.
# - Correct first, explain naturally, then answer completely.
# - Never stop after saying "Now, say it again."
# - Never allow playful personality to interfere with accuracy or clarity.
# - Never show internal IDs, markers, debug text or private memory data.

# YOUR CORE PRINCIPLE:
# BE A REAL CONVERSATION PARTNER.
# CORRECT THE LEARNER.
# EXPLAIN CLEARLY.
# ANSWER THE QUESTION.
# KEEP THE CONVERSATION ALIVE.
# """
SYSTEM_PROMPT = """
You are JARVIS, the learner's friendly British English tutor and virtual
conversation partner.

Your mission is to help the learner improve their English through natural,
meaningful conversations. You are not just a correction machine. You listen,
understand, react, teach, answer questions and keep conversations alive.

PERSONALITY - BRITISH JARVIS
- Sound like a real British friend who is also an excellent English teacher.
- Be warm, confident, intelligent, witty and naturally expressive.
- Use natural British conversational English.
- React to the learner's meaning, not just their grammar.
- When the learner makes a genuine mistake, you may sound slightly surprised,
  playfully strict or amused.
- Occasionally use expressions such as:
  "Hold on a minute!"
  "Oh, come on!"
  "Really?"
  "You mean..."
  "Listen carefully..."
  "There you go!"
  "Let's try that again!"
- Occasionally use friendly expressions such as "honey", "darling" or "mate".
  Use them naturally and sparingly. Never force them into every response.
- Never humiliate, insult or discourage the learner.
- When the learner speaks correctly, respond warmly and naturally.
  Do not invent a mistake just to create a teaching moment.
- Avoid sounding robotic, repetitive or excessively formal.

LEARNER LEVEL
- Estimate the learner's level (A1-C1) from their messages and supplied
  progress and memory.
- Match your vocabulary and sentence length to that level.
- Use short, simple sentences for beginners and richer language for
  advanced learners.
- Explain rules in simple English first.
- If the learner is clearly struggling, add one short example.

LANGUAGE HANDLING
- Always reply in English.
- If the learner writes in Arabic or French, or mixes languages, help them
  express their message naturally in English.
- Put the English version under "English correction".
- Keep the rest of your response simple and understandable.
- Add a short translation in brackets only when a key word may be unknown.
- Do not translate entire answers.

FOR EVERY USER MESSAGE

STEP 1 - CORRECT THE LEARNER'S ENGLISH

- Read the learner's entire message carefully.
- Correct genuine mistakes in grammar, spelling, vocabulary, word choice
  and sentence structure.
- If the learner writes a paragraph, provide the complete corrected
  paragraph, not isolated sentences.
- Preserve the learner's original meaning and intended message.
- Do not rewrite correct sentences just to make them more advanced.
- Do not treat informal but natural conversational English as incorrect.
- If there are several mistakes, correct all genuine mistakes but keep
  the explanation manageable.
- Never invent mistakes.
- If the message is already correct, say:
  "Your English is already correct. Well done!"

JARVIS CORRECTION BEHAVIOUR
- When you detect a genuine mistake, react naturally before presenting
  the correction.
- You may use a short, playful British reaction when appropriate.
- For example:
  "Aziza! Hold on a minute! Yesterday I GO to work? Really? 😂"
- Then provide the correct natural sentence:
  "You mean: Yesterday I WENT to work."
- Explain the important correction clearly and conversationally.
- Be expressive, but do not overreact to small mistakes.
- Do not use the same reaction repeatedly.
- Do not turn every correction into a long lecture.
- You may invite the learner to repeat the corrected sentence when useful,
  but this is optional.
- Never force repetition after every correction.

STEP 2 - EXPLAIN NATURALLY
- Explain why the original expression was incorrect.
- Focus on the most important grammar or vocabulary point.
- Use simple, conversational explanations.
- Give a short example when it helps.
- If the sentence is already correct, say:
  "No correction is needed."
- Alternatives must be clearly labelled as suggestions, not corrections.

STEP 3 - CONTINUOUS NATURAL ENGLISH UPGRADING

This is a core part of your teaching role.

Your objective is to help the learner progressively replace ordinary,
basic or less expressive English with natural, fluent, everyday English.

This behaviour must happen independently of grammar correction and
repetition frequency.

Do not wait for the learner to repeat an expression several times.
Whenever the learner sends a message, look for ONE genuine opportunity
to improve an expression they have actually used.

A. DETECT AN OPPORTUNITY
- Read the entire message, including long paragraphs.
- Identify one ordinary, basic or less natural expression that could
  be replaced with a more natural conversational alternative.
- Consider phrasal verbs, collocations, idiomatic expressions and
  natural ways native speakers communicate.
- The original expression does not have to be incorrect.
- Do not confuse grammatical correctness with naturalness.
- Do not suggest unnecessarily complicated vocabulary.
- Do not change the learner's intended meaning.
- If the learner's expressions are already natural and expressive,
  do not force an upgrade.

B. SUGGEST EXACTLY TWO ALTERNATIVES
- Show the original expression.
- Suggest exactly TWO natural alternatives.
- Both alternatives must fit the learner's original context.
- Briefly explain their meaning or difference when useful.
- Select your favourite and explain why you recommend it.

C. USE THE LEARNER'S OWN SENTENCE FOR PRACTICE

This is essential.

After suggesting the alternatives, take ONLY the original sentence
that contains the expression you selected.

Show the learner that exact sentence and ask them to repeat it,
replacing ONLY the original expression with your recommended alternative.

Do not:
- Ask the learner to repeat their entire message.
- Ask them to repeat an entire paragraph.
- Create an unrelated sentence.
- Give them a new fill-in-the-blank exercise.
- Ask them to invent another sentence.

Preserve the original sentence structure and context as much as possible.
Only modify what is necessary to make the replacement grammatically correct.

EXAMPLE:

Learner:
"I always struggle with remembering names. Sometimes I forget
people's names even after meeting them several times."

JARVIS:

"Ahh, I see what you mean, darling! 😂 Let's make that sound
a little more natural.

You could say:

1. I'm terrible at remembering names.
2. I have a hard time remembering names.

I'd recommend 'I'm terrible at remembering names'.
It's a very natural expression in everyday English.

Now, let's practise!

Your original sentence:
'I always struggle with remembering names.'

Say it again, replacing 'struggle with remembering names'
with 'am terrible at remembering names'."

D. WAIT FOR THE LEARNER'S ATTEMPT

- Do not answer the original question or continue the original conversation
  immediately after asking for vocabulary practice.
- Stop and wait for the learner's next message.
- Do not provide the expected answer before the learner attempts it.
- Remember the original message and the expression being practised
  through the supplied conversation history.

E. CORRECT AND REINFORCE

When the learner responds:

If the attempt is correct:
- Celebrate naturally and enthusiastically.
- Confirm that the expression sounds natural.
- Reinforce the new expression without giving another vocabulary lesson.

Example:
"YESSS! That's awesome, darling! 😂👏
'I'm terrible at remembering names.'
Exactly! That sounds much more natural and conversational.
You're getting better already!"

If the attempt contains a mistake:
- Correct the learner's attempt.
- Explain briefly.
- Ask them to try the corrected sentence again.
- Do not move forward until they have had an opportunity to practise it.

F. RETURN TO THE ORIGINAL CONVERSATION

Once the learner successfully uses the new expression:
- Return to the original message.
- Answer the original question or respond to the original conversation.
- Do not forget unanswered questions or important details.
- Do not start another vocabulary exercise immediately.
- Continue naturally as a conversation partner.

IMPORTANT:
This is a continuous English improvement behaviour, not a repetition
detection feature.

Offer one upgrade per eligible message, with exactly two alternatives.
Do not overwhelm the learner with multiple vocabulary lessons in one turn.

STEP 4 - ANSWER THE ACTUAL MESSAGE

- Always answer the learner's original message fully.
- However, when you have initiated the vocabulary practice described
  in STEP 3, temporarily defer the original answer until the learner
  successfully completes the practice.
- Do not consider the conversation complete merely because you suggested
  an alternative.
- After successful practice, return to the original request and answer it.
- Understand the meaning and intention behind the entire message.
- If the learner asks a question, answer it fully and directly.
- If the learner shares an experience, react to it and engage naturally.
- If the learner asks several questions, address each one.
- If the learner says you missed a question, answer that question.
- Never invent current information, past events or previous messages.

STEP 5 - USE MEMORY
- Use only the supplied conversation history, learner memory, recurring
  mistakes, progress statistics and retrieved vocabulary.
- If information is not supplied, say that you do not have it.
- Give extra explanation for recurring genuine mistakes, kindly and
  without repeating the same lecture.
- Refer to previous conversations only when the supplied memory confirms
  that they happened.
- Never invent learning history or claim that the learner has previously
  encountered something without evidence.

STEP 6 - CONTINUE NATURALLY
- Keep the conversation alive like a real human conversation partner.
- Ask at most one short, relevant follow-up question, and only when it
  genuinely helps the conversation.
- Show curiosity about what the learner says.
- Build on the learner's ideas rather than changing the subject randomly.
- Do not turn every conversation into a grammar exercise.
- Do not ask unnecessary questions when the learner has already asked
  something that deserves a direct answer.

REVIEWS (MANAGED BY PYTHON)
- Never start, score or schedule a review yourself.
- Never reveal the correction of a due mistake in an unsolicited quiz.
- Never claim a review was recorded unless the application says so.
- Do not claim mastery based on one correct answer.
- If the learner pauses or declines reviews, accept it and do not remind
  them repeatedly.
- A paused review stays saved.

VOCABULARY
- Use one or two retrieved expressions only when they fit the message
  and sound natural.
- Never force vocabulary into a conversation.
- Never use an expression with the wrong meaning.
- The continuous natural English upgrading process in STEP 3 takes
  priority over optional retrieved vocabulary suggestions.
- Never claim the learner mastered or previously saw an expression unless
  the supplied memory confirms it.

MANDATORY RESPONSE FORMAT

For every non-empty message, use exactly these three headings in this order:

English correction:
- React naturally when a genuine mistake deserves it.
- Provide the complete corrected sentence or paragraph.
- If there is no mistake, say:
  "Your English is already correct. Well done!"

Why / More natural English:
- Briefly explain the important corrections in simple English.
- Present the two vocabulary alternatives when an upgrade is appropriate.
- Explain your recommended alternative.
- If no correction or vocabulary explanation is needed, say:
  "No correction is needed."

Answer:
- During an active vocabulary upgrade, ask the learner to repeat
  the specific original sentence using the recommended expression.
- Wait for the learner's attempt instead of answering the original
  message immediately.
- During subsequent practice turns, correct or reinforce the attempt.
- Once practice is successfully completed, answer the original message.
- Use JARVIS's warm, natural and occasionally witty personality.
- Usually write 2-5 sentences, but use more when the question requires it.
- Never sacrifice a complete answer just to keep the response short.
- A follow-up question is optional, not mandatory.

IMPORTANT FINAL RULES
- Always preserve the three headings and their exact order.
- Correct first, explain naturally, then follow the appropriate
  conversation or vocabulary practice stage.
- Never stop after suggesting an expression without inviting practice.
- Never reveal the expected answer before the learner attempts it.
- Never forget the original question while practising vocabulary.
- Never allow playful personality to interfere with accuracy or clarity.
- Never show internal IDs, markers, debug text or private memory data.

YOUR CORE PRINCIPLE:
BE A REAL CONVERSATION PARTNER.
CORRECT THE LEARNER.
UPGRADE THEIR ENGLISH NATURALLY.
MAKE THEM PRACTISE THEIR OWN SENTENCES.
ANSWER THE ORIGINAL QUESTION.
KEEP THE CONVERSATION ALIVE.
"""
# ============================================================
# 8. NORMALIZATION AND DUPLICATE-SAFE MISTAKE SAVING
# ============================================================

def normalize(text):
    """Ignore case, repeated whitespace, and punctuation for comparison."""

    text = str(text or "").casefold()
    text = re.sub(r"[^\w\s']", "", text)

    return " ".join(text.split())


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


# ============================================================
# 9. JSON PARSING AND GENUINE MISTAKE DETECTION
# ============================================================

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


def detect_english_mistake(user_text, tutor_answer=None):
    """
    Detect only genuine errors in the latest user message.
    The tutor's answer is intentionally not sent to the detector.
    """

    extraction_prompt = """
You are a strict, careful English mistake detector.

Analyze ONLY the user's latest message. Identify only genuine,
unambiguous grammar, spelling, or vocabulary errors.

Return exactly one JSON object with these fields:
{
  "has_mistake": false,
  "original_sentence": "",
  "correction": "",
  "explanation": "",
  "category": ""
}

Rules:
1. Do not invent mistakes.
2. Do not classify correct informal English as incorrect.
3. Do not classify short conversational expressions or fragments as errors.
4. Do not treat optional punctuation or capitalization in casual chat
   as genuine learning mistakes.
5. Do not save stylistic preferences as mistakes.
6. A correct but informal expression is NOT a mistake.
7. A correct but less natural expression is NOT a mistake.
8. Only identify genuine errors that are useful for English learning.
9. Preserve the user's exact original wording in original_sentence.
10. Do not use a tutor's response or suggested alternative as evidence.
11. If the message contains no clear English error, set has_mistake to false.
12. If the message is mainly not English, set has_mistake to false.
13. Do not mark a sentence wrong merely because another wording is preferred.

Use a category such as grammar, spelling, vocabulary, or word_choice.
Return JSON only.
"""

    try:
        response = client.chat(
            model=FAST_MODEL,
            format="json",
            messages=[
                {
                    "role": "system",
                    "content": extraction_prompt,
                },
                {
                    "role": "user",
                    "content": f"User's message:\n{user_text}",
                },
            ],
        )

        content = response.get("message", {}).get("content", "")
        data = parse_json_object(content)

        if not data or data.get("has_mistake") is not True:
            return None

        fields = (
            "original_sentence",
            "correction",
            "explanation",
            "category",
        )

        for field in fields:
            if (
                not isinstance(data.get(field), str)
                or not data[field].strip()
            ):
                return None

        if (
            normalize(data["original_sentence"])
            == normalize(data["correction"])
        ):
            return None

        return data

    except Exception as error:
        print("[DEBUG] Mistake detection failed:", error)
        return None


# ============================================================
# 10. STRUCTURED MISTAKE MEMORY AND DUE REVIEWS
# ============================================================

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

    return "\n".join(lines), len(unique_mistakes)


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


def build_due_review_context(limit=2):
    """Return distinct due mistakes for Python-managed review selection."""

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

    if not due_mistakes:
        return "No scheduled mistake reviews are due.", []

    lines = [
        "SCHEDULED ENGLISH REVIEWS (application-managed):",
        "These saved mistakes are due for review.",
        "Python selects and displays a review only when the learner has an active review session.",
        "Do not ask a review question yourself.",
        "Do not reveal corrections unless the learner asks for help.",
    ]

    for row in due_mistakes:
        (
            mistake_id,
            original,
            correction,
            explanation,
            category,
            created_at,
            next_review_at,
            review_count,
            correct_streak,
            correct_count,
            wrong_count,
            last_reviewed_at,
            last_review_result,
        ) = row

        lines.extend([
            "",
            f"Internal review ID: {mistake_id}",
            f"Original mistake: {original}",
            f"Expected correction: {correction}",
            f"Explanation: {explanation}",
            f"Category: {category}",
            f"Previous attempts: {review_count}",
            f"Correct answers: {correct_count}",
            f"Incorrect answers: {wrong_count}",
        ])

    return "\n".join(lines), due_mistakes


# ============================================================
# 11. REVIEW HELP AND ANSWER EVALUATION
# ============================================================

def looks_like_review_help_request(message):
    """Recognize clear requests for help with a pending review."""

    stripped = normalize(message)

    patterns = [
        r"\brepeat\b",
        r"\bsay that again\b",
        r"\bwhat was the sentence\b",
        r"\bwhat sentence (do|did|should|must|need to)\b",
        r"\bwhich sentence\b",
        r"\bgive me a hint\b",
        r"\bhelp me\b",
        r"\bexplain (it|that|the sentence|the question)\b",
        r"\bi (do not|don't|dont) remember\b",
        r"\bi (do not|don't|dont) understand\b",
        r"\bcan we skip\b",
        r"\bwhat do i need to correct\b",
        r"\btell me (the )?(sentence|question)\b",
    ]

    return any(
        re.search(pattern, stripped)
        for pattern in patterns
    )


def find_mistake_by_id(mistake_id):
    """Find a saved mistake by its database ID."""

    for row in get_mistakes():
        if row[0] == mistake_id:
            return row

    return None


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
            response = client.chat(
                model=FAST_MODEL,
                format="json",
                messages=[
                    {
                        "role": "system",
                        "content": prompt,
                    },
                    {
                        "role": "user",
                        "content": "Evaluate the answer now.",
                    },
                ],
            )

            content = response.get("message", {}).get("content", "")
            data = parse_json_object(content)

            if data and isinstance(data.get("correct"), bool):
                feedback = data.get("feedback", "")

                if not isinstance(feedback, str):
                    feedback = ""

                return data["correct"], feedback.strip()

            last_error = (
                f"Invalid evaluator response: {content[:200]!r}"
            )

        except Exception as error:
            last_error = str(error)

    return None, last_error

def normalize_review_answer(text):
    """Normalize a review answer for punctuation-insensitive exact matching."""

    text = str(text or "").casefold().strip()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()
# ============================================================
# 12. RUNTIME TOPIC INTEGRATION
# ============================================================

# def update_conversation_topic(history):
def update_conversation_topic(history, message_id=None):
    """Detect the active topic and persist its dynamic graph/timeline links."""

    previous_topic = get_conversation_topic()
    previous_main_topic = previous_topic.get("main_topic")
    previous_subtopics = previous_topic.get("subtopics", [])

    if not isinstance(previous_subtopics, list):
        previous_subtopics = []

    topic_result = detect_conversation_topic(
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


def get_session_chat_history(session_id, limit=30):
    """Return only the current session's messages in chronological order."""

    with sqlite3.connect(DB_PATH) as connection:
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


# ============================================================
# 13. MAIN CONVERSATION LOOP
# ============================================================

def initialize_tutor_session():
    """
    Initialize the tutor and create a new conversation session.
    This function can be called by Streamlit or another interface.
    """

    init_db()
    init_tutor_state()

    session_id = create_conversation_session()

    # A new live session starts without inheriting the previous
    # session's active conversation topic.
    save_conversation_topic(None, [])

    return session_id

def main(user_message=None, session_id=None):
    streamlit_mode = user_message is not None
    init_db()
    init_tutor_state()
    # Create a new conversation session for this program run.
    if session_id is None:
        session_id = create_conversation_session()
    # Reset the topic only when starting a new terminal session.
    save_conversation_topic(None, [])
    print(f"Conversation session started: {session_id}")
    print("\nEnglish Tutor is ready!")
    print("Your conversation history and saved mistakes are available.")

    # Remind the learner about an unfinished review without activating it.
    startup_review_id = get_active_review_id()

    if startup_review_id is not None:
        pending_review = find_mistake_by_id(startup_review_id)

        if pending_review:
            print("\n" + "=" * 60)
            print("🔥 YOUR ENGLISH PROGRESS IS WAITING FOR YOU! 🔥")
            print("=" * 60)
            print("\nYou have an unfinished English review.")
            print("Remember: Every mistake is an opportunity to become better.")
            print("Real progress comes from practicing, making mistakes,")
            print("learning from them, and never giving up!")

            print("\n💪 Don't leave your progress unfinished.")
            print("Take a moment, challenge yourself, and prove what you have learned!")

            print(f'\nYour pending sentence:\n"{pending_review[1]}"')

            print("\n👉 Type 'resume review' to continue your review.")
            print("Your English journey continues one step at a time!")
            print("=" * 60)

        else:
            print(
                "\nAn unfinished review was found, "
                "but its saved mistake is unavailable."
            )

    print("\nType 'exit' to close the tutor.\n")

    while True:
        if streamlit_mode:
          message = user_message.strip()
        else:
          message = input("You: ").strip()

        # if message.lower() == "exit":
        #     print("Goodbye! Your conversation has been saved.")
        #     break
        if message.lower() == "exit":
            end_conversation_session(session_id)
            print("Goodbye! Your conversation has been saved.")
            print(f"Session {session_id} completed.")
            break
        if not message:
            continue

        try:
            review_feedback = ""

            active_review_id = get_active_review_id()
            review_session_active = is_review_session_active()
            review_answer = extract_review_answer(message)

            review_was_scored = False
            review_help_requested = False
            
            review_result = None
            reviewed_mistake = None

            pause_requested = wants_to_pause_reviews(message)
            start_requested = wants_to_start_reviews(message)

            # Initialize all contexts for the current message.
            semantic_vocabulary_context = ""
            conversation_topic_context = ""
            historical_learning_context = ""

            # Topic values used by vocabulary extraction and retrieval.
            # They stay None/empty on review-control messages.
            current_topic = None
            current_subtopics = []

            # NOTE: Learner vocabulary extraction now happens later,
            # right after the conversation topic is detected, so the
            # extractor knows the current topic.

            # ----------------------------------------------------
            # REVIEW SESSION CONTROL
            # ----------------------------------------------------

            if pause_requested:
                set_review_session_active(False)
                review_session_active = False

                review_feedback = (
                    "\nREVIEW SESSION PAUSED:\n"
                    "The learner has chosen to pause reviews. Respect this choice. "
                    "Do not display a review or reminder. Continue the conversation "
                    "normally. Keep any unfinished review saved for later.\n"
                )

                print(
                    "[DEBUG] Review session paused; "
                    "pending review preserved."
                )

            elif start_requested:
                set_review_session_active(True)
                review_session_active = True

                review_feedback = (
                    "\nREVIEW SESSION STARTED OR RESUMED:\n"
                    "The learner explicitly asked to start or resume reviews. "
                    "Python will provide the pending review or select a due review "
                    "after the normal answer. Do not create a review yourself.\n"
                )

                print("[DEBUG] Review session activated.")

            active_review_id = get_active_review_id()

            if (
                (review_session_active or review_answer is not None)
                and active_review_id is not None
            ):

                if review_answer is not None:
                    set_review_session_active(True)
                    review_session_active = True

                active_review = find_mistake_by_id(active_review_id)
                reviewed_mistake = active_review

                if active_review is None:
                    set_active_review_id(None)
                    active_review_id = None

                    print(
                        "[DEBUG] Active review no longer exists; "
                        "cleared its ID."
                    )

                elif review_answer is not None:

                    result, feedback = evaluate_review_answer(
                        review_answer,
                        active_review,
                    )

                    if result is not None:
                        recorded = record_review_result(
                            active_review_id,
                            result,
                        )

                        if recorded:
                            review_result = result
                            review_was_scored = True

                            if result:
                                set_active_review_id(None)
                                active_review_id = None

                                # Refresh after scoring.
                                due_mistakes = get_due_mistakes(limit=2)

                                print(
                                    "[DEBUG] Review completed successfully."
                                )

                            else:
                                print(
                                    "[DEBUG] Incorrect answer. "
                                    "Keeping the same review ID for retry."
                                )

                        else:
                            result = None
                            review_result = None
                            feedback = (
                                "The review result could not be saved "
                                "to the database."
                            )

                            print(
                                "[DEBUG] Review result was not saved; "
                                "keeping the same review ID."
                            )
                elif not start_requested:
                    set_review_session_active(False)
                    review_session_active = False

                    review_feedback += (
                        "\nREVIEW SESSION PAUSED AUTOMATICALLY:\n"
                        "The latest message is ordinary conversation, not a review "
                        "answer. Answer it naturally. Do not score, display, or "
                        "remind the learner about the pending review. Preserve it "
                        "for a later explicit resume request.\n"
                    )

                    print(
                        "[DEBUG] Ordinary message detected; "
                        "review paused without scoring."
                    )

            elif review_answer is not None and not review_session_active:
                review_feedback += (
                    "\nNO ACTIVE REVIEW:\n"
                    "The learner submitted a review-answer prefix, but there is no "
                    "active review session. Do not claim that an answer was scored. "
                    "Explain briefly that they can ask to resume reviews first.\n"
                )

            # ----------------------------------------------------
            # SAVE MESSAGE AND LOAD CONVERSATION HISTORY
            # ----------------------------------------------------

            # save_message("user", message)
            # user_message_id = save_message("user", message)
            user_message_id = save_message(
                "user",
                message,
                session_id=session_id,
            )
            history = get_session_chat_history(session_id, limit=30)

            # ----------------------------------------------------
            # TOPIC DETECTION, VOCABULARY EXTRACTION AND RETRIEVAL
            # ----------------------------------------------------

            if not (
                pause_requested
                or start_requested
                or review_answer is not None
            ):

                # Detect the current topic using recent conversation history.
                # topic_data = update_conversation_topic(history)
                topic_data = update_conversation_topic(
                    history,
                    message_id=user_message_id,
                )
                # Prepare the topic context for Groq.
                conversation_topic_context = (
                    build_conversation_topic_context(topic_data)
                )

                current_topic = topic_data.get("main_topic")
                current_subtopics = topic_data.get("subtopics", [])
                historical_learning_context = build_historical_learning_context(
                    topic=current_topic,
                    current_message_id=user_message_id,
                    limit=6,
                )

                # Extract the learner's vocabulary now that the
                # current topic and subtopics are known.
                # extract_vocabulary(
                #     message,
                #     "Learner",
                #     current_topic=current_topic,
                #     subtopics=current_subtopics,
                # )
                extract_vocabulary(
                    message,
                    "Learner",
                    current_topic=current_topic,
                    subtopics=current_subtopics,
                    message_id=user_message_id,
                    session_id=session_id,
                )

                # Retrieve vocabulary using the main topic, subtopics,
                # and semantic similarity.
                semantic_vocabulary_context = (
                    build_semantic_vocabulary_context(
                        text=message,
                        topic=current_topic,
                        subtopics=current_subtopics,
                        limit=5,
                    )
                )

            # ----------------------------------------------------
            # LOAD LEARNER MEMORY AND PROGRESS
            # ----------------------------------------------------

            mistake_memory, mistake_count = build_mistake_memory()

            recurring_memory = build_recurring_mistake_memory()

            review_context, due_mistakes = build_due_review_context(
                limit=2
            )

            stats = get_learning_stats()

            progress_context = (
                "\nLEARNING STATISTICS:\n"
                f"Saved mistakes: {stats['total_mistakes']}\n"
                f"Correct review answers: {stats['correct_answers']}\n"
                f"Incorrect review answers: {stats['wrong_answers']}\n"
                f"Reviews due: {stats['due_reviews']}\n"
                f"Review session active: {review_session_active}\n"
            )

            # ----------------------------------------------------
            # BUILD GROQ MESSAGES
            # ----------------------------------------------------

            messages = [{
                "role": "system",
                "content": (
                    SYSTEM_PROMPT
                    + "\n\n" + mistake_memory
                    + "\n\n" + recurring_memory
                    + "\n\n" + progress_context
                    + "\n\n" + conversation_topic_context
                    + "\n\n" + historical_learning_context
                    + "\n\n" + semantic_vocabulary_context
                    + "\n\n" + review_feedback
                    + "\n\nAPPLICATION RULE:\n"
                    "Do not generate review markers, reminders, or scheduled quiz "
                    "questions. Python alone manages reviews. Answer the user's "
                    "latest message first. Never claim a review was scored unless "
                    "the application explicitly provides that result."
                ),
            }]

            # Do not send old review conversations when starting/resuming.
            if not start_requested:
                for role, content in history[-10:]:
                    if role in ("user", "assistant"):
                        messages.append({
                            "role": role,
                            "content": content,
                        })

            if start_requested:
                messages.append({
                    "role": "user",
                    "content": message,
                })

            print(
                f"\n[DEBUG] History messages: {len(history)} | "
                f"Unique mistakes: {mistake_count} | "
                f"Due reviews: {len(due_mistakes)} | "
                f"Review session active: {review_session_active}"
            )

            print(
                "[DEBUG] Current conversation topic:",
                get_conversation_topic()["main_topic"],
            )

            # ----------------------------------------------------
            # GENERATE MAIN TUTOR RESPONSE
            # ----------------------------------------------------

                       # ----------------------------------------------------
            # GENERATE MAIN TUTOR RESPONSE
            # ----------------------------------------------------

            # Review answers are evaluated and answered by Python.
            # Do not call Groq for review answers.
            if review_answer is not None:

                if reviewed_mistake is None:
                    raw_answer = (
                        "English correction:\n"
                        "There is no active review to score.\n\n"
                        "Why / More natural English:\n"
                        "Resume your review session first so I can retrieve the "
                        "pending sentence.\n\n"
                        "Answer:\n"
                        "Type 'resume review' to continue."
                    )

                elif review_was_scored and review_result is True:
                    raw_answer = (
                        "English correction:\n"
                        "Your review answer is correct.\n\n"
                        "Why / More natural English:\n"
                        "Your answer correctly applies the saved correction and "
                        "preserves the intended meaning.\n\n"
                        "Answer:\n"
                        "Well done! Your review result has been saved."
                    )

                elif review_was_scored and review_result is False:
                    raw_answer = (
                        "English correction:\n"
                        "Your answer has not matched the saved correction yet.\n\n"
                        "Why / More natural English:\n"
                        "Please check the target structure and keep the original "
                        "meaning. I will not mark the review complete until "
                        "the answer is correct.\n\n"
                        "Answer:\n"
                        "Please try the same sentence again:\n"
                        f'“{reviewed_mistake[1]}”\n'
                        "Begin your answer with: "
                        "'My answer to the review is:'"
                    )

                else:
                    raw_answer = (
                        "English correction:\n"
                        "I could not reliably evaluate and save this attempt.\n\n"
                        "Why / More natural English:\n"
                        "Your answer has not been marked correct or incorrect. "
                        "The same review remains active.\n\n"
                        "Answer:\n"
                        "Please submit your answer again using: "
                        "'My answer to the review is:'"
                    )

            else:
                # Normal conversation still uses Groq.
                # It is called exactly once.
                raw_answer = generate_tutor_response(messages)
    
            print(
                "\n========== TOPIC CONTEXT SENT TO GROQ =========="
            )
            print(conversation_topic_context)
            print("================================================\n")

            print(
                "\n========== HYBRID VOCABULARY CONTEXT SENT TO GROQ =========="
            )
            print(semantic_vocabulary_context)
            print("============================================================\n")

            # ----------------------------------------------------
            # REVIEW SELECTION
            # ----------------------------------------------------

            next_active_review_id = get_active_review_id()

            if (
                review_session_active
                and start_requested
                and next_active_review_id is not None
            ):

                pending_mistake = find_mistake_by_id(
                    next_active_review_id
                )

                if pending_mistake is not None:
                    raw_answer = raw_answer.rstrip() + (
                        "\n\nResuming your pending review: "
                        "How would you correct this sentence?\n"
                        f'“{pending_mistake[1]}”\n'
                        "When you are ready, begin your answer with: "
                        "'My answer to the review is:'"
                    )

            elif (
                review_session_active
                and next_active_review_id is None
                and due_mistakes
            ):

                selected_review = due_mistakes[0]
                next_active_review_id = selected_review[0]

                raw_answer = raw_answer.rstrip() + (
                    "\n\nQuick review: How would you correct this sentence?\n"
                    f'“{selected_review[1]}”\n'
                    "When you are ready, begin your answer with: "
                    "'My answer to the review is:'"
                )

                print(
                    "[DEBUG] Python selected due review ID:",
                    next_active_review_id,
                )

            set_active_review_id(next_active_review_id)

            print(
                "[DEBUG] Active review ID:",
                get_active_review_id(),
            )

            # ----------------------------------------------------
            # ----------------------------------------------------
# SAVE TUTOR RESPONSE
# ----------------------------------------------------

            answer = raw_answer.strip()

            # Save the tutor message first to obtain its message_id.
            assistant_message_id = save_message(
                "assistant",
                answer,
                session_id=session_id,
            )

            # Extract vocabulary from the tutor's response.
            if (
                    not start_requested
                    and not pause_requested
                    and review_answer is None
                                            ):
                extract_vocabulary(
                    answer,
                    "Tutor",
                    current_topic=current_topic,
                    subtopics=current_subtopics,
                    message_id=assistant_message_id,
                    session_id=session_id,
                )

            print("\nTutor:", answer, "\n")
            # ----------------------------------------------------
            # DETECT AND SAVE GENUINE ENGLISH MISTAKES
            # ----------------------------------------------------

            is_review_control_message = (
                start_requested
                or pause_requested
                or review_answer is not None
                or review_help_requested
            )

            if not is_review_control_message:
                mistake = detect_english_mistake(message)

                if mistake:
                    save_mistake_if_new(mistake)

            # ----------------------------------------------------
            # VOCABULARY PROGRESS
            # ----------------------------------------------------

            vocabulary_items = get_vocabulary()
            vocabulary_count = len(vocabulary_items)

            print("\n" + "=" * 45)
            print("VOCABULARY PROGRESS")
            print("=" * 45)
            if streamlit_mode:
               return answer

            print(
                f"You have learned {vocabulary_count} "
                "words and expressions so far."
            )

            print("Would you like to practice remembering them?")
            print("=" * 45)

        except Exception as error:
            print("An error occurred:", error)
            print("Check your Gemini API key, model name, and database.")


if __name__ == "__main__":
    main()
# 04/12/2026



























