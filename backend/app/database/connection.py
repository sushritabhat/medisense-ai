"""
Database layer — works WITHOUT MongoDB.

Uses a local JSON file store (`data/db.json`) so the project runs on any
laptop with zero external services.  The public API (get_database / close_connection)
is identical to the previous Motor-based version, so no routes need to change.
"""

import json
import asyncio
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

# ─── Storage path ──────────────────────────────────────────────────────────────
DB_PATH = Path(__file__).parent.parent.parent / "data" / "db.json"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

_lock = threading.Lock()


# ─── JSON persistence helpers ──────────────────────────────────────────────────

def _load() -> Dict[str, List[dict]]:
    if DB_PATH.exists():
        try:
            with open(DB_PATH, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def _save(data: Dict[str, List[dict]]) -> None:
    with open(DB_PATH, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, default=_serialize)


def _serialize(obj):
    """JSON serialiser that handles datetime and ObjectId-like strings."""
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)


# ─── Query helpers ─────────────────────────────────────────────────────────────

def _matches(doc: dict, query: dict) -> bool:
    """Very small subset of MongoDB query syntax we actually use."""
    for key, value in query.items():
        # support dot-notation is not needed here
        doc_val = doc.get(key)
        if isinstance(value, dict):
            # handle operators: $gt, $lt, $in, $exists
            for op, operand in value.items():
                if op == "$gt"  and not (doc_val is not None and doc_val > operand):
                    return False
                elif op == "$lt" and not (doc_val is not None and doc_val < operand):
                    return False
                elif op == "$in"  and doc_val not in operand:
                    return False
                elif op == "$exists":
                    if operand and doc_val is None:
                        return False
        else:
            # Treat ObjectId-like objects as strings for comparison
            if doc_val != value and str(doc_val) != str(value):
                return False
    return True


def _apply_update(doc: dict, update: dict) -> dict:
    """Handles $set, $push, $inc operators."""
    for op, fields in update.items():
        if op == "$set":
            doc.update(fields)
        elif op == "$push":
            for k, v in fields.items():
                doc.setdefault(k, []).append(v)
        elif op == "$inc":
            for k, v in fields.items():
                doc[k] = doc.get(k, 0) + v
    return doc


# ─── Cursor (supports .skip / .limit / .sort and async-for) ───────────────────

class _Cursor:
    def __init__(self, docs: List[dict]):
        self._docs = docs
        self._skip_n = 0
        self._limit_n = None

    def skip(self, n: int) -> "_Cursor":
        self._skip_n = n
        return self

    def limit(self, n: int) -> "_Cursor":
        self._limit_n = n
        return self

    def sort(self, key_or_list, direction=None) -> "_Cursor":
        """Accepts both Motor's list-of-tuples and a single (key, dir) pair."""
        if isinstance(key_or_list, list):
            pairs = key_or_list
        else:
            pairs = [(key_or_list, direction if direction is not None else 1)]
        for key, direction in reversed(pairs):
            self._docs.sort(
                key=lambda d: (d.get(key) is None, d.get(key)),
                reverse=(direction == -1),
            )
        return self

    def __aiter__(self):
        docs = self._docs[self._skip_n:]
        if self._limit_n is not None:
            docs = docs[:self._limit_n]
        self._iter = iter(docs)
        return self

    async def __anext__(self):
        try:
            return next(self._iter)
        except StopIteration:
            raise StopAsyncIteration

    async def to_list(self, length=None):
        docs = self._docs[self._skip_n:]
        if self._limit_n is not None:
            docs = docs[:self._limit_n]
        if length is not None:
            docs = docs[:length]
        return docs


# ─── Collection ────────────────────────────────────────────────────────────────

class _InsertResult:
    def __init__(self, inserted_id: str):
        self.inserted_id = inserted_id


class _DeleteResult:
    def __init__(self, deleted_count: int):
        self.deleted_count = deleted_count


class _UpdateResult:
    def __init__(self, matched_count: int, modified_count: int):
        self.matched_count = matched_count
        self.modified_count = modified_count


class _Collection:
    def __init__(self, name: str):
        self._name = name

    # ── internal helpers ──────────────────────────────────────────────────────

    def _read(self) -> List[dict]:
        with _lock:
            data = _load()
            return data.get(self._name, [])

    def _write_all(self, docs: List[dict]) -> None:
        with _lock:
            data = _load()
            data[self._name] = docs
            _save(data)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    async def insert_one(self, document: dict) -> _InsertResult:
        import uuid
        # Normalise _id: store as plain string
        raw_id = document.get("_id")
        if raw_id is None:
            raw_id = uuid.uuid4().hex
        str_id = str(raw_id)
        document = {**document, "_id": str_id}
        docs = self._read()
        docs.append(document)
        self._write_all(docs)
        return _InsertResult(str_id)

    async def find_one(self, query: dict, *args, **kwargs) -> Optional[dict]:
        docs = self._read()
        for doc in docs:
            if _matches(doc, query):
                return doc
        return None

    def find(self, query: Optional[dict] = None, sort=None, **kwargs) -> _Cursor:
        docs = self._read()
        if query:
            docs = [d for d in docs if _matches(d, query)]
        cursor = _Cursor(list(docs))
        if sort:
            cursor.sort(sort)
        return cursor

    async def update_one(self, query: dict, update: dict, upsert: bool = False) -> _UpdateResult:
        docs = self._read()
        for i, doc in enumerate(docs):
            if _matches(doc, query):
                docs[i] = _apply_update(doc, update)
                self._write_all(docs)
                return _UpdateResult(1, 1)
        if upsert:
            new_doc = {}
            new_doc = _apply_update(new_doc, update)
            docs.append(new_doc)
            self._write_all(docs)
        return _UpdateResult(0, 0)

    async def update_many(self, query: dict, update: dict) -> _UpdateResult:
        docs = self._read()
        count = 0
        for i, doc in enumerate(docs):
            if _matches(doc, query):
                docs[i] = _apply_update(doc, update)
                count += 1
        if count:
            self._write_all(docs)
        return _UpdateResult(count, count)

    async def delete_one(self, query: dict) -> _DeleteResult:
        docs = self._read()
        for i, doc in enumerate(docs):
            if _matches(doc, query):
                docs.pop(i)
                self._write_all(docs)
                return _DeleteResult(1)
        return _DeleteResult(0)

    async def delete_many(self, query: dict) -> _DeleteResult:
        docs = self._read()
        before = len(docs)
        docs = [d for d in docs if not _matches(d, query)]
        self._write_all(docs)
        return _DeleteResult(before - len(docs))

    async def count_documents(self, query: Optional[dict] = None) -> int:
        docs = self._read()
        if query:
            docs = [d for d in docs if _matches(d, query)]
        return len(docs)

    async def drop(self) -> None:
        self._write_all([])


# ─── Database proxy ────────────────────────────────────────────────────────────

class _Database:
    """Attribute access returns a _Collection, just like a Motor database object."""

    def __getattr__(self, name: str) -> _Collection:
        return _Collection(name)

    def __getitem__(self, name: str) -> _Collection:
        return _Collection(name)


# ─── Singleton ────────────────────────────────────────────────────────────────

_db_instance: Optional[_Database] = None


def get_database() -> _Database:
    global _db_instance
    if _db_instance is None:
        _db_instance = _Database()
        print(f"[DB] Using local JSON store at: {DB_PATH}")
    return _db_instance


async def close_connection() -> None:
    """No-op — JSON file is closed after every write automatically."""
    pass
