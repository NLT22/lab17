"""
Memory backends cho Multi-Memory Agent.
4 loại memory: short-term, long-term profile, episodic, semantic.
"""
import json
import os
from datetime import datetime
from typing import Any
from collections import deque

import chromadb
from chromadb.utils import embedding_functions


# ---------------------------------------------------------------------------
# 1. SHORT-TERM MEMORY — sliding window conversation buffer
# ---------------------------------------------------------------------------
class ShortTermMemory:
    def __init__(self, max_turns: int = 10):
        self._buffer: deque[dict] = deque(maxlen=max_turns * 2)  # user+assistant pairs

    def add(self, role: str, content: str) -> None:
        self._buffer.append({"role": role, "content": content})

    def get_recent(self, n_turns: int = 5) -> list[dict]:
        messages = list(self._buffer)
        return messages[-(n_turns * 2):]

    def clear(self) -> None:
        self._buffer.clear()

    def __len__(self) -> int:
        return len(self._buffer)


# ---------------------------------------------------------------------------
# 2. LONG-TERM PROFILE MEMORY — JSON-backed key-value store
# ---------------------------------------------------------------------------
class LongTermProfileMemory:
    def __init__(self, path: str = "profile_store.json"):
        self._path = path
        self._store: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if os.path.exists(self._path):
            with open(self._path, "r", encoding="utf-8") as f:
                self._store = json.load(f)

    def _save(self) -> None:
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._store, f, ensure_ascii=False, indent=2)

    def set(self, key: str, value: Any) -> None:
        """Upsert: fact mới luôn ghi đè fact cũ (conflict handling)."""
        self._store[key] = value
        self._save()

    def get(self, key: str, default: Any = None) -> Any:
        return self._store.get(key, default)

    def get_all(self) -> dict:
        return dict(self._store)

    def delete(self, key: str) -> None:
        self._store.pop(key, None)
        self._save()


# ---------------------------------------------------------------------------
# 3. EPISODIC MEMORY — JSON log store (append + retrieve)
# ---------------------------------------------------------------------------
class EpisodicMemory:
    def __init__(self, path: str = "episodic_store.json"):
        self._path = path
        self._episodes: list[dict] = []
        self._load()

    def _load(self) -> None:
        if os.path.exists(self._path):
            with open(self._path, "r", encoding="utf-8") as f:
                self._episodes = json.load(f)

    def _save(self) -> None:
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._episodes, f, ensure_ascii=False, indent=2)

    def add_episode(self, task: str, outcome: str, context: str = "") -> None:
        episode = {
            "id": len(self._episodes) + 1,
            "timestamp": datetime.now().isoformat(),
            "task": task,
            "outcome": outcome,
            "context": context,
        }
        self._episodes.append(episode)
        self._save()

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """Keyword search trên task + outcome + context."""
        query_lower = query.lower()
        scored = []
        for ep in self._episodes:
            text = f"{ep['task']} {ep['outcome']} {ep['context']}".lower()
            score = sum(1 for word in query_lower.split() if word in text)
            if score > 0:
                scored.append((score, ep))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [ep for _, ep in scored[:top_k]]

    def get_recent(self, n: int = 5) -> list[dict]:
        return self._episodes[-n:]


# ---------------------------------------------------------------------------
# 4. SEMANTIC MEMORY — Chroma vector store (real, local)
# ---------------------------------------------------------------------------
class SemanticMemory:
    def __init__(self, collection_name: str = "semantic_memory", persist_dir: str = "./chroma_db"):
        self._client = chromadb.PersistentClient(path=persist_dir)
        # Dùng default embedding (sentence-transformers all-MiniLM-L6-v2)
        self._ef = embedding_functions.DefaultEmbeddingFunction()
        self._col = self._client.get_or_create_collection(
            name=collection_name,
            embedding_function=self._ef,
        )

    def add_document(self, doc_id: str, text: str, metadata: dict | None = None) -> None:
        kwargs: dict = {"ids": [doc_id], "documents": [text]}
        if metadata:
            kwargs["metadatas"] = [metadata]
        self._col.upsert(**kwargs)

    def search(self, query: str, top_k: int = 3) -> list[str]:
        if self._col.count() == 0:
            return []
        results = self._col.query(
            query_texts=[query],
            n_results=min(top_k, self._col.count()),
        )
        return results["documents"][0] if results["documents"] else []

    def delete(self, doc_id: str) -> None:
        self._col.delete(ids=[doc_id])
