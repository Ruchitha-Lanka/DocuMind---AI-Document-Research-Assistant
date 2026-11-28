"""Storage for document records and chat history.

Uses MongoDB when reachable; otherwise falls back to memory so the app still runs.
Both classes expose the same methods.
"""
from datetime import datetime, timezone

from pymongo import MongoClient

from .config import MONGO_DB, MONGO_URI


def _now():
    return datetime.now(timezone.utc).isoformat()


class MongoDatabase:
    def __init__(self):
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        client.admin.command("ping")  # raises if MongoDB is not reachable
        db = client[MONGO_DB]
        self.documents = db["documents"]
        self.messages = db["messages"]
        self.messages.create_index([("session_id", 1), ("created_at", 1)])
        self.kind = "mongodb"

    def add_document(self, doc):
        self.documents.insert_one(dict(doc))

    def list_documents(self):
        return list(self.documents.find({}, {"_id": 0}).sort("uploaded_at", -1))

    def get_document(self, doc_id):
        return self.documents.find_one({"id": doc_id}, {"_id": 0})

    def delete_document(self, doc_id):
        return self.documents.delete_one({"id": doc_id}).deleted_count > 0

    def add_message(self, session_id, role, content, sources=None):
        self.messages.insert_one({
            "session_id": session_id, "role": role, "content": content,
            "sources": sources or [], "created_at": _now(),
        })

    def get_history(self, session_id):
        return list(self.messages.find({"session_id": session_id}, {"_id": 0}).sort("created_at", 1))

    def clear_history(self, session_id):
        self.messages.delete_many({"session_id": session_id})


class MemoryDatabase:
    def __init__(self):
        self.docs = {}
        self.msgs = []
        self.kind = "memory"

    def add_document(self, doc):
        self.docs[doc["id"]] = dict(doc)

    def list_documents(self):
        return sorted(self.docs.values(), key=lambda d: d["uploaded_at"], reverse=True)

    def get_document(self, doc_id):
        return self.docs.get(doc_id)

    def delete_document(self, doc_id):
        return self.docs.pop(doc_id, None) is not None

    def add_message(self, session_id, role, content, sources=None):
        self.msgs.append({
            "session_id": session_id, "role": role, "content": content,
            "sources": sources or [], "created_at": _now(),
        })

    def get_history(self, session_id):
        return [m for m in self.msgs if m["session_id"] == session_id]

    def clear_history(self, session_id):
        self.msgs = [m for m in self.msgs if m["session_id"] != session_id]


def create_database():
    try:
        db = MongoDatabase()
        print("[db] Connected to MongoDB")
        return db
    except Exception as e:
        print(f"[db] MongoDB unavailable ({e.__class__.__name__}); using in-memory storage. Data resets on restart.")
        return MemoryDatabase()
