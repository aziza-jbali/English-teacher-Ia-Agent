import tempfile
from pathlib import Path

from jarvis import memory


# ============================================================
# ISOLATED TEST DATABASE
# ============================================================

original_db_path = memory.DB_PATH
temp_dir = tempfile.TemporaryDirectory()
memory.DB_PATH = Path(temp_dir.name) / "test_memory.db"

passed = 0
failed = 0


def test(name, condition):
    global passed, failed

    if condition:
        passed += 1
        print(f"[PASS] {name}")
    else:
        failed += 1
        print(f"[FAIL] {name}")


def fake_embedding(term):
    vectors = {
        "calibrate": [1.0, 0.0, 0.0],
        "calibration": [0.99, 0.01, 0.0],
        "oceanography": [0.0, 1.0, 0.0],
        "marine biology": [0.0, 0.9, 0.1],
    }
    return vectors.get(term.lower(), [0.0, 0.0, 1.0])


try:
    print("\n========== INITIALIZATION ==========\n")

    memory.init_db()
    test("Database initialization", memory.DB_PATH.exists())

    # No Gemini API calls during this test.
    memory.generate_embedding = fake_embedding

    # ========================================================
    # 1. DYNAMIC TOPIC CREATION AND NORMALIZATION
    # ========================================================

    print("\n========== DYNAMIC TOPICS ==========\n")

    with memory.get_connection() as conn:
        topic_id, topic_name = memory._get_or_create_topic(
            conn, "Marine Biology"
        )

        same_id, same_name = memory._get_or_create_topic(
            conn, "  MARINE BIOLOGY  "
        )

    test("Topic creation", topic_id is not None)
    test("Canonical topic returned", topic_name == "Marine Biology")
    test("Duplicate topic prevention", topic_id == same_id)
    test("Normalization", memory.normalize_topic_name(
        "Marine-Biology"
    ) == "marine biology")

    # ========================================================
    # 2. TOPIC ALIASES
    # ========================================================

    print("\n========== TOPIC ALIASES ==========\n")

    test(
        "Add topic alias",
        memory.add_topic_alias(
            "Marine Biology", "Study of Marine Life"
        )
    )

    with memory.get_connection() as conn:
        alias_id, alias_name = memory._find_topic(
            conn, "Study of Marine Life"
        )

    test("Alias resolves to original topic", alias_id == topic_id)

    # ========================================================
    # 3. DYNAMIC GRAPH RELATIONSHIPS
    # ========================================================

    print("\n========== TOPIC GRAPH ==========\n")

    test(
        "Create parent-child relationship",
        memory.add_topic_relationship(
            "Marine Biology",
            "Coral Reefs",
            source="test",
        )
    )

    test(
        "Create second parent",
        memory.add_topic_relationship(
            "Oceanography",
            "Coral Reefs",
            source="test",
        )
    )

    test(
        "Create related topic",
        memory.add_topic_relationship(
            "Marine Biology",
            "Oceanography",
            relationship_type="related_to",
            confidence=0.90,
            source="test",
        )
    )

    with memory.get_connection() as conn:
        coral_id, _ = memory._find_topic(conn, "Coral Reefs")

        parents = conn.execute("""
            SELECT t.name
            FROM topic_relationships r
            JOIN topics t ON t.id = r.parent_topic_id
            WHERE r.child_topic_id = ?
              AND r.relationship_type = 'parent_child'
        """, (coral_id,)).fetchall()

    parent_names = {row[0] for row in parents}

    test(
        "Multiple parents preserved",
        {"Marine Biology", "Oceanography"}.issubset(parent_names)
    )

    test(
        "Reject hierarchy cycle",
        memory.add_topic_relationship(
            "Coral Reefs",
            "Marine Biology",
            source="test",
        ) is False
    )

    test(
        "No graph cycles detected",
        memory.detect_topic_cycles() == []
    )

    # ========================================================
    # 4. SESSIONS AND CONVERSATION HISTORY
    # ========================================================

    print("\n========== SESSIONS AND MESSAGES ==========\n")

    session_id = memory.create_conversation_session()

    test("Create conversation session", session_id is not None)

    message_id = memory.save_message(
        "user",
        "I want to learn about marine biology.",
        session_id=session_id,
    )

    test("Save conversation message", message_id is not None)

    history = memory.get_chat_history()

    test(
        "Retrieve conversation history",
        any(
            "marine biology" in str(row).lower()
            for row in history
        )
    )

    # ========================================================
    # 5. LEARNING TIMELINE
    # ========================================================

    print("\n========== LEARNING TIMELINE ==========\n")

    event_id = memory.save_learning_event(
        event_type="topic_started",
        message_id=message_id,
        topic="Marine Biology",
        session_id=session_id,
    )

    duplicate_event_id = memory.save_learning_event(
        event_type="topic_started",
        message_id=message_id,
        topic="Marine Biology",
        session_id=session_id,
    )

    test("Save learning event", event_id is not None)

    test(
        "Prevent duplicate event for same message",
        event_id == duplicate_event_id
    )

    memory.save_learning_event(
        event_type="subtopic_encountered",
        message_id=message_id,
        topic="Marine Biology",
        subtopic="Coral Reefs",
        session_id=session_id,
    )

    timeline = memory.get_learning_history(
        topic="Marine Biology",
        session_id=session_id,
    )

    test("Retrieve topic timeline", len(timeline) >= 2)

    test(
        "Retrieve subtopic timeline",
        any(row[6] == "Coral Reefs" for row in timeline)
    )

    # ========================================================
    # 6. VOCABULARY STORAGE
    # ========================================================

    print("\n========== VOCABULARY MEMORY ==========\n")

    vocab_id = memory.save_vocabulary(
        term="calibrate",
        item_type="word",
        meaning_ar="يعاير",
        definition_en="To adjust something accurately.",
        topic="Marine Biology",
        source="user",
        message_id=message_id,
        session_id=session_id,
    )

    test("Save vocabulary", vocab_id is not None)

    # Save another item with a child topic.
    child_vocab_id = memory.save_vocabulary(
        term="oceanography",
        item_type="word",
        meaning_ar="علم المحيطات",
        topic="Oceanography",
        source="tutor",
        session_id=session_id,
    )

    test("Save tutor vocabulary", child_vocab_id is not None)

    all_vocab = memory.get_vocabulary()

    test(
        "Retrieve all vocabulary",
        any(row[0] == vocab_id for row in all_vocab)
    )

    search_results = memory.search_vocabulary("calibrate")

    test("Search vocabulary", any(
        row[0] == vocab_id for row in search_results
    ))

    # ========================================================
    # 7. DUPLICATE VOCABULARY AND OCCURRENCES
    # ========================================================

    print("\n========== VOCABULARY OCCURRENCES ==========\n")

    duplicate_id = memory.save_vocabulary(
        term="calibrate",
        item_type="word",
        meaning_ar="يعاير",
        topic="Marine Biology",
        source="user",
        message_id=message_id,
        session_id=session_id,
    )

    with memory.get_connection() as conn:
        occurrence = conn.execute("""
            SELECT occurrence_count
            FROM vocabulary_items
            WHERE id = ?
        """, (vocab_id,)).fetchone()[0]

    test("Duplicate vocabulary reuses ID", duplicate_id == vocab_id)
    test("Occurrence count increases", occurrence >= 2)

    # ========================================================
    # 8. GRAPH-BASED VOCABULARY RETRIEVAL
    # ========================================================

    print("\n========== GRAPH RETRIEVAL ==========\n")

    # Add a vocabulary item directly linked to the child.
    coral_vocab_id = memory.save_vocabulary(
        term="marine biology",
        item_type="expression",
        meaning_ar="علم الأحياء البحرية",
        topic="Coral Reefs",
        source="user",
    )

    parent_results = memory.retrieve_vocabulary_by_topic(
        "Marine Biology", limit=20
    )

    parent_ids = {row[0] for row in parent_results}

    test(
        "Parent retrieves child-topic vocabulary",
        coral_vocab_id in parent_ids
    )

    second_parent_results = memory.retrieve_vocabulary_by_topic(
        "Oceanography", limit=20
    )

    test(
        "Second parent retrieves shared child vocabulary",
        coral_vocab_id in {row[0] for row in second_parent_results}
    )

    # ========================================================
    # 9. SEMANTIC RETRIEVAL AND RELATIONSHIPS
    # ========================================================

    print("\n========== SEMANTIC RETRIEVAL ==========\n")

    similar_vocab_id = memory.save_vocabulary(
        term="calibration",
        item_type="word",
        meaning_ar="المعايرة",
        topic="Oceanography",
        source="user",
    )

    semantic_results = memory.search_semantic_vocabulary(
        "calibrate", limit=10
    )

    test(
        "Semantic search returns matching vocabulary",
        any(item["id"] == similar_vocab_id for item in semantic_results)
    )

    relationships = memory.get_semantic_relationships(vocab_id)

    test(
        "Semantic relationship retrieval",
        any(item["id"] == similar_vocab_id for item in relationships)
    )

    # ========================================================
    # 10. HYBRID RETRIEVAL
    # ========================================================

    print("\n========== HYBRID RETRIEVAL ==========\n")

    hybrid_results = memory.hybrid_retrieve_vocabulary(
        query="calibrate",
        topic="Marine Biology",
        subtopics=["Coral Reefs"],
        limit=20,
    )

    hybrid_ids = {item["id"] for item in hybrid_results}

    test("Hybrid retrieval returns results", len(hybrid_results) > 0)

    test(
        "Hybrid retrieval merges topic and semantic results",
        vocab_id in hybrid_ids and similar_vocab_id in hybrid_ids
    )

    # Topic-only retrieval must work without a semantic query.
    topic_only = memory.hybrid_retrieve_vocabulary(
        query="",
        topic="Marine Biology",
        limit=20,
    )

    test("Topic-only retrieval", len(topic_only) > 0)

    # ========================================================
    # 11. VOCABULARY UPDATE AND DELETE
    # ========================================================

    print("\n========== VOCABULARY MANAGEMENT ==========\n")

    test(
        "Update vocabulary",
        memory.update_vocabulary(
            vocab_id,
            meaning_en="To adjust precisely.",
        )
    )

    test(
        "Change vocabulary topic",
        memory.update_vocabulary(
            vocab_id,
            topic="Oceanography",
        )
    )

    test(
        "Delete vocabulary",
        memory.delete_vocabulary(coral_vocab_id)
    )

    # ========================================================
    # 12. OLD MISTAKE MEMORY AND REVIEW
    # ========================================================

    print("\n========== MISTAKE MEMORY ==========\n")

    mistake_id = memory.save_mistake(
        "He go to work yesterday.",
        "He went to work yesterday.",
        "Use the past simple tense.",
        "Verb Tense",
    )

    test("Save mistake", mistake_id is not None)

    mistakes = memory.get_mistakes()

    test(
        "Retrieve mistakes",
        any(row[0] == mistake_id for row in mistakes)
    )

    test(
        "Record correct review",
        memory.record_review_result(mistake_id, True)
    )

    test(
        "Record incorrect review",
        memory.record_review_result(mistake_id, False)
    )

    stats = memory.get_learning_stats()

    test("Retrieve learning statistics", stats["total_mistakes"] >= 1)

    # ========================================================
    # 13. SESSION COMPLETION
    # ========================================================

    print("\n========== SESSION COMPLETION ==========\n")

    memory.end_conversation_session(session_id)

    with memory.get_connection() as conn:
        status = conn.execute("""
            SELECT status
            FROM conversation_sessions
            WHERE id = ?
        """, (session_id,)).fetchone()

    test(
        "End conversation session",
        status is not None and status[0] == "completed"
    )

    # ========================================================
    # FINAL REPORT
    # ========================================================

    print("\n" + "=" * 55)
    print("MEMORY TEST SUMMARY")
    print("=" * 55)
    print(f"PASSED: {passed}")
    print(f"FAILED: {failed}")
    print(f"TOTAL:  {passed + failed}")

    if failed:
        print("\nSome tests failed. Do not move to tutor.py yet.")
    else:
        print("\nALL TESTS PASSED.")

finally:
    memory.DB_PATH = original_db_path
    temp_dir.cleanup()
