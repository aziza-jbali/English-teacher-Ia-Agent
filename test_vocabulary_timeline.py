
import sqlite3
from pathlib import Path

import memory


# 1. Use a completely separate test database.
TEST_DB = Path(__file__).parent / "learner_memory_test.db"

if TEST_DB.exists():
    TEST_DB.unlink()

memory.DB_PATH = TEST_DB

# 2. Avoid real Gemini API calls.
memory.generate_embedding = lambda term: [1.0, 0.0, 0.0]

# 3. Initialize the test database.
memory.init_db()

print("\nTEST 1: Create session")

session_id = memory.create_conversation_session()
print("Session ID:", session_id)

print("\nTEST 2: Save first user message")

message_1 = memory.save_message(
    "user",
    "I need to overcome difficulties",
    session_id
)

print("Message ID:", message_1)

print("\nTEST 3: Introduce new vocabulary")

vocabulary_id = memory.save_vocabulary(
    term="overcome difficulties",
    item_type="expression",
    meaning_ar="التغلب على الصعوبات",
    source="user",
    topic="Personal Development"
)

print("Vocabulary ID:", vocabulary_id)

assert vocabulary_id is not None

print("\nTEST 4: Verify vocabulary and graph link")

with memory.get_connection() as conn:

    item = conn.execute("""
        SELECT id, term, occurrence_count, topic, source
        FROM vocabulary_items
        WHERE id = ?
    """, (vocabulary_id,)).fetchone()

    links = conn.execute("""
        SELECT t.name
        FROM vocabulary_topic_links v
        JOIN topics t ON t.id = v.topic_id
        WHERE v.vocabulary_id = ?
    """, (vocabulary_id,)).fetchall()

print("Vocabulary:", item)
print("Topic links:", links)

assert item is not None
assert item[1] == "overcome difficulties"
assert any(row[0] == "Personal Development" for row in links)

print("PASS: Vocabulary saved and linked to Topic Graph")

print("\nTEST 5: Save second user message")

message_2 = memory.save_message(
    "user",
    "I overcame difficulties yesterday",
    session_id
)

print("Message ID:", message_2)

print("\nTEST 6: Reencounter existing vocabulary")

vocabulary_id_2 = memory.save_vocabulary(
    term="overcome difficulties",
    item_type="expression",
    meaning_ar="التغلب على الصعوبات",
    source="user",
    topic="Personal Development"
)

assert vocabulary_id_2 == vocabulary_id

with memory.get_connection() as conn:
    item = conn.execute("""
        SELECT occurrence_count
        FROM vocabulary_items
        WHERE id = ?
    """, (vocabulary_id,)).fetchone()

print("Occurrence count:", item[0])

assert item[0] == 2

print("PASS: Existing vocabulary reencountered")
print("\nTEST 7: Record vocabulary learning event")

event_id = memory.save_learning_event(
    event_type="vocabulary_encountered",
    message_id=message_2,
    vocabulary_id=vocabulary_id,
    topic="Personal Development"
)

print("Learning Event ID:", event_id)

assert event_id is not None

print("\nTEST 8: Verify Timeline links")

with memory.get_connection() as conn:
    event = conn.execute("""
        SELECT
            event_type,
            message_id,
            vocabulary_id,
            topic,
            session_id
        FROM learning_history
        WHERE id = ?
    """, (event_id,)).fetchone()

print("Learning Event:", event)

assert event is not None
assert event[0] == "vocabulary_encountered"
assert event[1] == message_2
assert event[2] == vocabulary_id
assert event[3] == "Personal Development"
assert event[4] == session_id

print("PASS: Learning event linked to message, vocabulary, topic and session")

print("\nTEST 9: Check whether normalize_topic creates unknown topics")

with memory.get_connection() as conn:
    before = conn.execute(
        "SELECT COUNT(*) FROM topics"
    ).fetchone()[0]

print("Topics before lookup:", before)

result = memory.normalize_topic("Asteroid Mining")

with memory.get_connection() as conn:
    after = conn.execute(
        "SELECT COUNT(*) FROM topics"
    ).fetchone()[0]

print("Lookup result:", result)
print("Topics after lookup:", after)

if after > before:
    print("FAIL: normalize_topic created a topic during lookup")
else:
    print("PASS: normalize_topic did not create a topic")


print("\nTEST 10: Check whether historical retrieval creates topics")

with memory.get_connection() as conn:
    before = conn.execute(
        "SELECT COUNT(*) FROM topics"
    ).fetchone()[0]

variants = memory._get_topic_variants(
    ["Quantum Archaeology"]
)

with memory.get_connection() as conn:
    after = conn.execute(
        "SELECT COUNT(*) FROM topics"
    ).fetchone()[0]

print("Retrieved variants:", variants)
print("Topics before retrieval:", before)
print("Topics after retrieval:", after)

if after > before:
    print("FAIL: Historical retrieval created a topic")
else:
    print("PASS: Historical retrieval did not create a topic")
