import hashlib
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import gridfs
from dotenv import load_dotenv
from pymongo import MongoClient

from jarvis.lesson_reader import read_text, extract_items


load_dotenv()
client = MongoClient(os.getenv("MONGODB_URI"), serverSelectionTimeoutMS=5000)
db = client["english_tutor"]
files = gridfs.GridFS(db, collection="pdfselflearner")


def save_file(data, filename):
    """Store a file once and return its ID."""
    sha256 = hashlib.sha256(data).hexdigest()
    existing = files.find_one({"sha256": sha256})
    if existing:
        print("Already stored.")
        return existing._id
    file_id = files.put(data, filename=filename, sha256=sha256)
    print("Saved.")
    return file_id


def extract_lesson(file_id):
    """Extract once, then reuse the saved result."""
    existing = db.extractions.find_one({"file_id": file_id})
    if existing:
        return existing

    stored = files.get(file_id)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / ("lesson" + Path(stored.filename).suffix.lower())
        path.write_bytes(stored.read())
        text = read_text(path)

    data = extract_items(text)
    document = {
        "file_id": file_id,
        "filename": stored.filename,
        "text": text,
        "vocabulary": data.get("vocabulary", []),
        "grammar": data.get("grammar", []),
        "status": "pending",
        "created_at": datetime.now(timezone.utc),
    }
    db.extractions.insert_one(document)
    return document


if __name__ == "__main__":
    path = Path(sys.argv[1])
    print("File ID:", save_file(path.read_bytes(), path.name))
