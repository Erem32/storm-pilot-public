"""Uses several processor cores at once."""

import multiprocessing
import os
from concurrent.futures import ProcessPoolExecutor


def several_programs(count: int) -> ProcessPoolExecutor:
    """Starts new Python programs that share the work.

    Each of them does small matrix multiplications. If numpy also split those up, they would slow each other down. With the
    champion's brain, one measurement then took over a minute instead of 4 seconds.
    """
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    return ProcessPoolExecutor(count, multiprocessing.get_context("spawn"))
