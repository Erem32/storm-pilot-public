"""The list of experiments in PostgreSQL. One experiment is one whole training run.

Several workers use the list at the same time. Each one takes an experiment, reports after every generation that it is
still alive, and saves the result. When a worker dies, its reports stop, and somebody else gets the experiment.
"""

import os
import time
from dataclasses import asdict, dataclass

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from storm_pilot.training.run import Settings

DEAD_AFTER = 120  # seconds without a report
WAIT_FOR_DATABASE = 60  # seconds. In a cluster, everything starts at the same time
TRIES = 3  # an experiment that kills three workers is probably broken itself

TABLE = """
CREATE TABLE IF NOT EXISTS experiments (
    id          serial PRIMARY KEY,
    question    text NOT NULL,              -- what we want to find out, for example "brain size"
    answer      text NOT NULL,              -- the version that is tried here, for example "4 cells"
    settings    jsonb NOT NULL UNIQUE,      -- the settings of the training. Never the same one twice
    status      text NOT NULL DEFAULT 'waiting' CHECK (status IN ('waiting', 'running', 'done', 'failed')),
    tries       int NOT NULL DEFAULT 0,
    worker      text,
    last_report timestamptz,
    progress    jsonb,                      -- the numbers of the newest generation
    result      jsonb,
    error       text,
    started     timestamptz,
    ended       timestamptz
)
"""

# SKIP LOCKED is the important part: when two workers ask at the same moment, the second one doesn't wait for the first
# one's experiment. It skips it and takes the next.
TAKE = """
UPDATE experiments
SET status = 'running', worker = %(worker)s, tries = tries + 1, started = now(), last_report = now(), progress = NULL
WHERE id = (
    SELECT id FROM experiments
    WHERE status = 'waiting'
       OR (status = 'running' AND last_report < now() - make_interval(secs => %(dead_after)s))
    ORDER BY id
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
RETURNING id, settings, tries
"""

# Every message checks that the experiment still belongs to this worker. A worker that was thought dead may wake up again.
STILL_MINE = "WHERE id = %(id)s AND worker = %(worker)s AND status = 'running'"


class Lost(Exception):
    """Somebody else has the experiment now, so this worker must stop working on it."""


@dataclass
class Experiment:
    id: int
    settings: Settings


def _connect(address: str) -> psycopg.Connection:
    give_up = time.monotonic() + WAIT_FOR_DATABASE
    while True:
        try:
            return psycopg.connect(address, autocommit=True, row_factory=dict_row)
        except psycopg.OperationalError:
            if time.monotonic() > give_up:
                raise
            time.sleep(1)


class Queue:
    def __init__(self, address: str | None = None):
        self.database = _connect(address or os.environ["DATABASE_URL"])
        with self.database.transaction():
            # One after the other. PostgreSQL reports an error if two workers create the same table at the same moment.
            self.database.execute("SELECT pg_advisory_xact_lock(1)")
            self.database.execute(TABLE)

    def add(self, question: str, answer: str, settings: Settings) -> bool:
        """Returns False if exactly this experiment is already in the list."""
        added = self.database.execute(
            "INSERT INTO experiments (question, answer, settings) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
            [question, answer, Jsonb(asdict(settings))],
        )
        return added.rowcount == 1

    def take(self, worker: str, dead_after: float = DEAD_AFTER) -> Experiment | None:
        """The next experiment, or None if there is nothing to do."""
        while row := self.database.execute(TAKE, {"worker": worker, "dead_after": dead_after}).fetchone():
            if row["tries"] <= TRIES:
                return Experiment(row["id"], Settings(**row["settings"]))
            self.fail(row["id"], worker, f"{TRIES} workers died while working on it")
        return None

    def report(self, id: int, worker: str, progress: dict) -> None:
        self._change("last_report = now(), progress = %(value)s", id, worker, Jsonb(progress))

    def finish(self, id: int, worker: str, result: dict) -> None:
        self._change("status = 'done', ended = now(), result = %(value)s", id, worker, Jsonb(result))

    def fail(self, id: int, worker: str, error: str) -> None:
        self._change("status = 'failed', ended = now(), error = %(value)s", id, worker, error)

    def give_back(self, id: int, worker: str) -> None:
        """For a worker that is asked to stop. This doesn't count as a try."""
        self._change("status = 'waiting', worker = NULL, tries = tries - 1, error = %(value)s", id, worker, None)

    def count(self) -> dict[str, int]:
        """How many experiments are waiting, running, done and failed."""
        rows = self.database.execute("SELECT status, count(*) FROM experiments GROUP BY status").fetchall()
        return {"waiting": 0, "running": 0, "done": 0, "failed": 0} | {row["status"]: row["count"] for row in rows}

    def results(self) -> list[dict]:
        return self.database.execute(
            "SELECT question, answer, settings, result FROM experiments WHERE status = 'done' ORDER BY id"
        ).fetchall()

    def _change(self, what: str, id: int, worker: str, value) -> None:
        changed = self.database.execute(
            f"UPDATE experiments SET {what} {STILL_MINE}", {"id": id, "worker": worker, "value": value}
        )
        if changed.rowcount == 0:
            raise Lost(f"Experiment {id} doesn't belong to {worker} any more")
