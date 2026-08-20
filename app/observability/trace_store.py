"""Trace Store persistence to JSONL and memory index."""

import json
from pathlib import Path
import threading
from typing import Any
from app.core.tracing import RequestTrace
from app.core.logging import get_logger

logger = get_logger(__name__)


class TraceStore:
    """Stores request execution traces to disk and indexed memory."""

    def __init__(self, trace_file_path: str = "data/traces.jsonl"):
        self.trace_file_path = trace_file_path
        self._memory_index: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._ensure_dir()
        self._load_existing()

    def _ensure_dir(self) -> None:
        path = Path(self.trace_file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

    def _load_existing(self) -> None:
        """Load traces from file into memory index if present."""
        path = Path(self.trace_file_path)
        if not path.exists():
            return

        with self._lock:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            data = json.loads(line)
                            trace_id = data.get("trace_id")
                            if trace_id:
                                self._memory_index[trace_id] = data
            except Exception as e:
                logger.warning(f"Could not load existing traces from {self.trace_file_path}: {e}")

    def save_trace(self, trace: RequestTrace) -> None:
        """Save a finalized trace."""
        data = trace.to_dict()
        trace_id = data["trace_id"]

        with self._lock:
            self._memory_index[trace_id] = data
            self._ensure_dir()
            try:
                with open(self.trace_file_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(data) + "\n")
            except Exception as e:
                logger.error(f"Failed to append trace {trace_id} to {self.trace_file_path}: {e}")

    def get_trace(self, trace_id: str) -> dict[str, Any] | None:
        """Retrieve trace by trace_id."""
        with self._lock:
            return self._memory_index.get(trace_id)

    def get_all_traces(self, limit: int = 100) -> list[dict[str, Any]]:
        """Retrieve recent traces."""
        with self._lock:
            traces = list(self._memory_index.values())
            traces.reverse()
            return traces[:limit]

    def clear(self) -> None:
        """Clear memory and on-disk traces."""
        with self._lock:
            self._memory_index.clear()
            path = Path(self.trace_file_path)
            if path.exists():
                path.unlink()
            logger.info("Trace store cleared.")
