"""These tests need a real PostgreSQL. Put its address into TEST_DATABASE_URL. Without it, they are skipped."""

import os
from concurrent.futures import ThreadPoolExecutor

import psycopg
import pytest

from storm_pilot.experiments.queue import TRIES, Lost, Queue
from storm_pilot.training.run import Settings

ADDRESS = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not ADDRESS, reason="TEST_DATABASE_URL is not set")


@pytest.fixture
def empty_database():
    """The tests use a schema of their own, so they never touch real experiments."""
    with psycopg.connect(ADDRESS, autocommit=True) as database:
        database.execute("DROP SCHEMA IF EXISTS queue_tests CASCADE")
        database.execute("CREATE SCHEMA queue_tests")


@pytest.fixture
def queue(empty_database):
    return open_queue()


def open_queue():
    return Queue(psycopg.conninfo.make_conninfo(ADDRESS, options="-c search_path=queue_tests"))


def fill(queue, count):
    for number in range(count):
        queue.add("a question", "an answer", Settings(name=str(number)))


def test_many_workers_can_start_at_the_same_moment(empty_database):
    with ThreadPoolExecutor(16) as pool:
        queues = list(pool.map(lambda _: open_queue(), range(16)))
    assert queues[0].count()["waiting"] == 0


def test_two_workers_never_take_the_same_experiment(queue):
    fill(queue, 60)

    def take_all(worker):
        mine = open_queue()  # every worker has its own connection, like in real life
        taken = []
        while experiment := mine.take(worker):
            taken.append(experiment.id)
        return taken

    with ThreadPoolExecutor(8) as pool:
        taken = [id for ids in pool.map(take_all, [f"worker-{i}" for i in range(8)]) for id in ids]
    assert len(taken) == 60
    assert len(set(taken)) == 60


def test_the_same_experiment_is_only_added_once(queue):
    assert queue.add("a question", "an answer", Settings(name="one"))
    assert not queue.add("a question", "an answer", Settings(name="one"))


def test_a_dead_workers_experiment_goes_to_somebody_else(queue):
    fill(queue, 1)
    first = queue.take("dies")
    assert queue.take("other") is None, "the first worker is still alive"
    second = queue.take("other", dead_after=0)
    assert second == first

    with pytest.raises(Lost):  # the first worker wasn't dead after all, only slow
        queue.finish(first.id, "dies", {"finished": 1})
    queue.finish(second.id, "other", {"finished": 0.5})
    assert [row["result"] for row in queue.results()] == [{"finished": 0.5}]


def test_an_experiment_that_kills_every_worker_is_given_up(queue):
    fill(queue, 1)
    for number in range(TRIES):
        assert queue.take(f"worker-{number}", dead_after=0)
    assert queue.take("one-more", dead_after=0) is None
    assert queue.count()["failed"] == 1


def test_a_worker_can_give_an_experiment_back(queue):
    fill(queue, 1)
    for _ in range(TRIES + 2):  # more often than it may die
        experiment = queue.take("polite")
        queue.give_back(experiment.id, "polite")
    assert queue.count() == {"waiting": 1, "running": 0, "done": 0, "failed": 0}
