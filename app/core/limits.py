"""Daily limits on paid AI calls, so a public link can't run up the bill.

Each paid call is counted per visitor (their browser's id AND their internet address, so clearing the
browser doesn't reset it) and for the whole app. Over a limit, Velan keeps working on its free offline
assistant and the phone's own speech recognition. Counts live in SQLite so a restart doesn't reset them.
"""
from __future__ import annotations

import sqlite3
import threading
from datetime import date
from pathlib import Path


class DailyLimits:
    def __init__(self, db_path: Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(db_path), check_same_thread=False)
        self._db.execute("CREATE TABLE IF NOT EXISTS usage (day TEXT, kind TEXT, who TEXT, n INTEGER, "
                         "PRIMARY KEY (day, kind, who))")
        self._db.commit()

    def _count(self, day: str, kind: str, who: str) -> int:
        row = self._db.execute("SELECT n FROM usage WHERE day=? AND kind=? AND who=?", (day, kind, who)).fetchone()
        return row[0] if row else 0

    def take(self, kind: str, visitor_keys: list[str], per_visitor: int, total: int) -> bool:
        """Use one of today's calls of `kind` if every visitor key and the app total are under their limits."""
        day = date.today().isoformat()
        keys = [k for k in visitor_keys if k]
        with self._lock:
            if per_visitor >= 0 and any(self._count(day, kind, k) >= per_visitor for k in keys):
                return False
            if total >= 0 and self._count(day, kind, "*") >= total:
                return False
            for who in keys + ["*"]:
                self._db.execute("INSERT INTO usage VALUES (?, ?, ?, 1) ON CONFLICT(day, kind, who) "
                                 "DO UPDATE SET n = n + 1", (day, kind, who))
            self._db.commit()
            return True

    def used(self, kind: str, who: str = "*") -> int:
        return self._count(date.today().isoformat(), kind, who)
