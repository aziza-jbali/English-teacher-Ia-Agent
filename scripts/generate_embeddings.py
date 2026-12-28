"""
Create the missing vocabulary embeddings. Calls Gemini and writes the real
database. Run from the project folder: python -m scripts.generate_embeddings
"""
import json

from jarvis.memory import EMBEDDING_MODEL, generate_embedding, get_connection


def main():
    with get_connection() as connection:
        items = connection.execute("""
            SELECT id, term FROM vocabulary_items
            WHERE embedding IS NULL OR embedding = ''
            ORDER BY id
        """).fetchall()

    print("Vocabulary items to process:", len(items))
    failed = 0

    for index, (item_id, term) in enumerate(items, start=1):
        try:
            embedding = generate_embedding(term)

            if not embedding:
                raise ValueError("Empty embedding returned")

            # One transaction per item, so finished work is kept.
            with get_connection() as connection:
                connection.execute("""
                    UPDATE vocabulary_items
                    SET embedding = ?, embedding_model = ?
                    WHERE id = ? AND (embedding IS NULL OR embedding = '')
                """, (json.dumps(embedding), EMBEDDING_MODEL, item_id))

            print(f"[{index}/{len(items)}] Embedded: {term}")

        except Exception as error:
            failed += 1
            print(f"Failed: {term} | Error: {error}")

    print(f"Processed: {len(items) - failed}, failed: {failed}")


if __name__ == "__main__":
    main()
