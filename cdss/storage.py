"""Small SQLite repository for API requests and analysis audit records."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


SCHEMA_PATH = Path(__file__).with_name("schema.sql")


class AnalysisStore:
    def __init__(self, path: str | Path):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 10000")
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def create(self, request: dict[str, Any], analysis: dict[str, Any]) -> None:
        with self.connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                """INSERT INTO requests
                   (tenant,idempotency_key,body_hash,analysis_id,case_id,emr,profile,created_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                tuple(request[key] for key in (
                    "tenant", "idempotency_key", "body_hash", "analysis_id",
                    "case_id", "emr", "profile", "created_at",
                )),
            )
            connection.execute(
                """INSERT INTO analyses
                   (analysis_id,case_id,provider,model,prompt_version,profile,status,created_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                tuple(analysis[key] for key in (
                    "analysis_id", "case_id", "provider", "model",
                    "prompt_version", "profile", "status", "created_at",
                )),
            )

    def find_idempotency(self, tenant: str, key: str) -> sqlite3.Row | None:
        with self.connection() as connection:
            return connection.execute(
                """SELECT r.body_hash, a.* FROM requests r
                   JOIN analyses a USING (analysis_id)
                   WHERE r.tenant=? AND r.idempotency_key=?""",
                (tenant, key),
            ).fetchone()

    def get(self, analysis_id: str) -> sqlite3.Row | None:
        with self.connection() as connection:
            return connection.execute(
                "SELECT * FROM analyses WHERE analysis_id=?", (analysis_id,)
            ).fetchone()

    def finish(self, analysis_id: str, values: dict[str, Any]) -> None:
        with self.connection() as connection:
            connection.execute(
                """UPDATE analyses SET provider=?,model=?,prompt_version=?,status=?,
                   duration_ms=?,tokens_in=?,tokens_out=?,raw_output=?,error=?,analysis_json=?
                   WHERE analysis_id=?""",
                tuple(values[key] for key in (
                    "provider", "model", "prompt_version", "status", "duration_ms",
                    "tokens_in", "tokens_out", "raw_output", "error", "analysis_json",
                )) + (analysis_id,),
            )
