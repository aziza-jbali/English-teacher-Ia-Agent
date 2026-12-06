"""Read-only audit of learner_memory.db. Run next to tutor.py:  python inspect_memory_db.py
It changes nothing. Paste the full output back so we can decide what to fix."""
import json
import sqlite3
from pathlib import Path

DB = Path(__file__).parent / "learner_memory.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)


def q(sql, params=()):
    return con.execute(sql, params).fetchall()


def section(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


section("1. Row counts")
for t in ("conversation_sessions", "conversations", "learning_history",
          "vocabulary_items", "topics", "vocabulary_topic_links", "mistakes"):
    try:
        print(f"{t:28s}", q(f"SELECT COUNT(*) FROM {t}")[0][0])
    except sqlite3.Error as e:
        print(f"{t:28s} ERROR: {e}")

section("2. learning_history: event types and missing links")
for r in q("SELECT event_type, COUNT(*), SUM(message_id IS NULL), "
           "SUM(session_id IS NULL), SUM(topic IS NULL), SUM(subtopic IS NULL) "
           "FROM learning_history GROUP BY event_type ORDER BY 2 DESC"):
    print(f"{r[0]:32s} total={r[1]:4d} no_msg={r[2]:4d} no_session={r[3]:4d} "
          f"no_topic={r[4]:4d} no_subtopic={r[5]:4d}")

section("3. Vocabulary events: source field (Learner vs Tutor) coverage")
src = {}
for (ctx,) in q("SELECT context FROM learning_history WHERE event_type IN "
                "('vocabulary_introduced','vocabulary_reencountered')"):
    try:
        s = (json.loads(ctx or "{}").get("source") or "MISSING")
    except Exception:
        s = "BAD_JSON"
    src[s] = src.get(s, 0) + 1
print(src)

section("4. Timestamp formats (UTC naive vs local ISO with offset)")
print("vocabulary_items.first_seen_at :", q("SELECT first_seen_at FROM vocabulary_items LIMIT 3"))
print("learning_history.event_date    :", q("SELECT event_date FROM learning_history LIMIT 3"))
print("conversations.created_at       :", q("SELECT created_at FROM conversations LIMIT 3"))

section("5. Vocabulary with NO introduction event (cannot give date/context)")
rows = q("SELECT v.id, v.term, v.first_seen_at FROM vocabulary_items v "
         "WHERE NOT EXISTS (SELECT 1 FROM learning_history h "
         "WHERE h.vocabulary_id=v.id AND h.event_type='vocabulary_introduced') "
         "ORDER BY v.id")
print(f"{len(rows)} items without vocabulary_introduced event")
for r in rows[:15]:
    print("  ", r)

section("6. Events whose message_id no longer resolves in conversations")
print(q("SELECT COUNT(*) FROM learning_history h WHERE h.message_id IS NOT NULL "
        "AND NOT EXISTS (SELECT 1 FROM conversations c WHERE c.id=h.message_id)")[0][0])

section("7. Items extracted from the test prompt itself (ids 386-390)")
for r in q("SELECT id, term, topic, source, first_seen_at FROM vocabulary_items "
           "WHERE id BETWEEN 386 AND 390"):
    print("  ", r)

section("8. Sessions: topic and message counts")
for r in q("SELECT s.id, s.started_at, s.main_topic, COUNT(c.id) FROM conversation_sessions s "
           "LEFT JOIN conversations c ON c.session_id=s.id GROUP BY s.id ORDER BY s.id DESC LIMIT 20"):
    print("  ", r)

section("9. Five sample records the tutor SHOULD have been able to return")
for r in q("SELECT v.term, v.meaning_en, h.event_date, h.topic, h.subtopic, "
           "json_extract(h.context,'$.source'), c.role, substr(c.content,1,120) "
           "FROM learning_history h JOIN vocabulary_items v ON v.id=h.vocabulary_id "
           "LEFT JOIN conversations c ON c.id=h.message_id "
           "WHERE h.event_type='vocabulary_introduced' AND v.id < 386 "
           "ORDER BY h.event_date ASC LIMIT 5"):
    print("  ", r)
