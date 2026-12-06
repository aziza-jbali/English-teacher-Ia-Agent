"""
Safe integration tests for memory.py.

Place this file beside memory.py, then run:
    python test_memory.py

The test redirects memory.DB_PATH to a temporary database and replaces
Gemini embeddings with deterministic local vectors. Your real database
and Gemini API are not used.
"""

import tempfile
from pathlib import Path

import memory as m


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print(f"[PASS] {message}")


def main():
    with tempfile.TemporaryDirectory(prefix="memory_test_") as temp_dir:
        # Isolate every test from the project's real learner_memory.db.
        m.DB_PATH = Path(temp_dir) / "test_learner_memory.db"

        # No network/API calls: deterministic local embedding.
        m.generate_embedding = lambda term: [1.0, 0.0, 0.0]

        print("\n=== 1. Database initialization ===")
        m.init_db()
        check(m.DB_PATH.exists(), "A separate test database was created")

        with m.get_connection() as conn:
            required_tables = {
                "topics",
                "topic_aliases",
                "topic_relationships",
                "vocabulary_topic_links",
                "vocabulary_items",
                "learning_history",
                "conversations",
                "conversation_sessions",
                "mistakes",
            }
            existing = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
        check(required_tables.issubset(existing), "All required tables exist")

        print("\n=== 2. Session and message linking ===")
        session_id = m.create_conversation_session()
        user_message_id = m.save_message(
            "user", "I am learning marine biology.", session_id
        )
        tutor_message_id = m.save_message(
            "assistant", "Marine ecosystems are fascinating.", session_id
        )
        check(session_id is not None, "Conversation session created")
        check(user_message_id != tutor_message_id, "User and tutor have distinct message IDs")

        print("\n=== 3. Vocabulary: user introduction ===")
        vocab_id = m.save_vocabulary(
            term="marine ecosystem",
            item_type="expression",
            meaning_ar="نظام بيئي بحري",
            definition_en="A community of marine organisms and their environment.",
            topic="Marine Biology",
            source="user",
            message_id=user_message_id,
            session_id=session_id,
        )
        check(vocab_id is not None, "User vocabulary item saved")

        print("\n=== 4. Vocabulary: tutor reuse ===")
        same_vocab_id = m.save_vocabulary(
            term="marine ecosystem",
            item_type="expression",
            meaning_ar="نظام بيئي بحري",
            definition_en="A community of marine organisms and their environment.",
            topic="Marine Biology",
            source="tutor",
            message_id=tutor_message_id,
            session_id=session_id,
        )
        check(same_vocab_id == vocab_id, "Tutor reuse matched the existing vocabulary item")

        with m.get_connection() as conn:
            occurrence = conn.execute(
                "SELECT occurrence_count FROM vocabulary_items WHERE id=?",
                (vocab_id,),
            ).fetchone()[0]
            events = conn.execute(
                """
                SELECT event_type, message_id, session_id
                FROM learning_history
                WHERE vocabulary_id=?
                ORDER BY id
                """,
                (vocab_id,),
            ).fetchall()

        check(occurrence == 1, "Tutor reuse did not inflate learner occurrence_count")
        check(len(events) == 2, "Both introduction and reencounter events were recorded")
        check(events[0][0] == "vocabulary_introduced", "First event is vocabulary_introduced")
        check(events[1][0] == "vocabulary_reencountered", "Second event is vocabulary_reencountered")
        check(events[0][1] == user_message_id, "User vocabulary event links to user_message_id")
        check(events[1][1] == tutor_message_id, "Tutor vocabulary event links to tutor_message_id")
        check(all(row[2] == session_id for row in events), "Both vocabulary events link to the correct session")

        print("\n=== 5. Dynamic graph and multiple parents ===")
        check(
            m.add_topic_relationship("Science", "Marine Biology", "parent_child"),
            "Science -> Marine Biology relationship accepted",
        )
        check(
            m.add_topic_relationship("Oceanography", "Marine Biology", "parent_child"),
            "Oceanography -> Marine Biology relationship accepted",
        )

        with m.get_connection() as conn:
            marine_id = conn.execute(
                "SELECT id FROM topics WHERE normalized_name='marine biology'"
            ).fetchone()[0]
            parent_count = conn.execute(
                """
                SELECT COUNT(DISTINCT parent_topic_id)
                FROM topic_relationships
                WHERE child_topic_id=? AND relationship_type='parent_child'
                """,
                (marine_id,),
            ).fetchone()[0]

        check(parent_count == 2, "One topic can have two different parents")

        print("\n=== 6. Cycle prevention ===")
        cycle_result = m.add_topic_relationship(
            "Marine Biology", "Science", "parent_child"
        )
        check(cycle_result is False, "A relationship that creates a cycle is rejected")
        check(m.detect_topic_cycles() == [], "No parent_child cycles exist")

        print("\n=== 7. Topic retrieval through descendants ===")
        results = m.retrieve_vocabulary_by_topic("Science", limit=10)
        retrieved_ids = {row[0] for row in results}
        check(vocab_id in retrieved_ids, "Searching the parent topic retrieves vocabulary linked to its descendant")

        print("\n=== 8. Hybrid semantic + topic retrieval ===")
        hybrid = m.hybrid_retrieve_vocabulary(
            query="marine ecosystem",
            topic="Science",
            limit=10,
        )
        hybrid_ids = {item["id"] for item in hybrid}
        check(vocab_id in hybrid_ids, "Hybrid retrieval returns the expected vocabulary item")
        hybrid_item = next(item for item in hybrid if item["id"] == vocab_id)
        check("topic" in hybrid_item["retrieval_sources"], "Hybrid result records topic retrieval source")
        check("semantic" in hybrid_item["retrieval_sources"], "Hybrid result records semantic retrieval source")

        print("\n=== 9. Read-only topic lookup ===")
        with m.get_connection() as conn:
            before = conn.execute("SELECT COUNT(*) FROM topics").fetchone()[0]
        variants = m._get_topic_variants(["A topic that does not exist"])
        with m.get_connection() as conn:
            after = conn.execute("SELECT COUNT(*) FROM topics").fetchone()[0]
        check(before == after, "Searching for an unknown topic does not create it")
        check(variants == ["A topic that does not exist"], "Unknown topic is retained for legacy matching")

        print("\n=== 10. Mistake and review system ===")
        mistake_id = m.save_mistake(
            original="She go to work yesterday.",
            correction="She went to work yesterday.",
            explanation="Use the past simple for a completed past action.",
            category="Verb Tense",
            message_id=user_message_id,
            session_id=session_id,
        )
        check(mistake_id is not None, "Mistake saved")

        with m.get_connection() as conn:
            conn.execute(
                "UPDATE mistakes SET next_review_at=datetime('now', 'localtime', '-1 minute') WHERE id=?",
                (mistake_id,),
            )

        due = m.get_due_mistakes(limit=10)
        check(any(row[0] == mistake_id for row in due), "Overdue mistake appears in due reviews")
        check(
            m.record_review_result(
                mistake_id,
                was_correct=True,
                message_id=tutor_message_id,
                session_id=session_id,
            ),
            "Review result recorded",
        )

        with m.get_connection() as conn:
            review_row = conn.execute(
                "SELECT review_count, correct_count, correct_streak FROM mistakes WHERE id=?",
                (mistake_id,),
            ).fetchone()
            review_event = conn.execute(
                """
                SELECT event_type, message_id, session_id
                FROM learning_history
                WHERE mistake_id=?
                ORDER BY id DESC LIMIT 1
                """,
                (mistake_id,),
            ).fetchone()

        check(review_row == (1, 1, 1), "Correct review updates counters and streak")
        check(review_event[0] == "review_answered", "Review timeline event recorded")
        check(review_event[1] == tutor_message_id, "Review event links to the supplied message")
        check(review_event[2] == session_id, "Review event links to the correct session")

        print("\n=== RESULT ===")
        print("ALL TESTS PASSED.")
        print(f"Temporary test database: {m.DB_PATH}")
        print("The project's original learner_memory.db was not touched.")


if __name__ == "__main__":
    main()
