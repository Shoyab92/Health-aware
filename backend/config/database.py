"""MongoDB connection singleton + index setup."""
from typing import Optional

from pymongo import ASCENDING, MongoClient
from pymongo.database import Database as MongoDatabase

from backend.utils.logger import get_logger


log = get_logger(__name__)


class Database:
    """Process-wide Mongo client. Call `Database.connect()` from the app factory."""

    _client: Optional[MongoClient] = None
    _db: Optional[MongoDatabase] = None

    @classmethod
    def connect(cls, uri: str, db_name: str) -> MongoDatabase:
        if cls._db is not None:
            return cls._db
        log.info("Connecting to MongoDB at %s (db=%s)", uri, db_name)
        cls._client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        # Trigger server selection so we fail fast if Mongo isn't reachable.
        cls._client.admin.command("ping")
        cls._db = cls._client[db_name]
        cls._ensure_indexes()
        return cls._db

    @classmethod
    def get(cls) -> MongoDatabase:
        if cls._db is None:
            raise RuntimeError("Database not initialized. Call Database.connect() first.")
        return cls._db

    @classmethod
    def _ensure_indexes(cls) -> None:
        db = cls._db
        assert db is not None
        db.users.create_index([("email", ASCENDING)], unique=True)
        db.diseases.create_index([("name", ASCENDING)], unique=True)
        db.chats.create_index([("user_id", ASCENDING), ("created_at", ASCENDING)])
        db.contacts.create_index([("created_at", ASCENDING)])
        db.doctors.create_index([("specialty", ASCENDING)])
        db.doctors.create_index([("city", ASCENDING)])
        db.doctors.create_index([("rating", ASCENDING)])
        db.doctors.create_index([("name", ASCENDING)])
