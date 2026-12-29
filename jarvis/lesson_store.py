"""Keep the original lesson files in MongoDB. The tutor uses lessons.py instead."""
import hashlib
import os
import sys
from pathlib import Path

import gridfs
from dotenv import load_dotenv
from pymongo import MongoClient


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


if __name__ == "__main__":
    path = Path(sys.argv[1])
    print("File ID:", save_file(path.read_bytes(), path.name))
