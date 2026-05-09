"""
Base class for all WAT tools.
Provides: logging, retries, timeout, .env config, incremental persistence.
"""

import os
import time
import random
import logging
import functools
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

LOGS_DIR = Path(os.getenv("LOGS_DIR", ".tmp/logs"))
LOGS_DIR.mkdir(parents=True, exist_ok=True)

TMP_DIR = Path(os.getenv("TMP_DIR", ".tmp"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "output"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))
DELAY_MIN = float(os.getenv("SCRAPING_DELAY_MIN", 1.5))
DELAY_MAX = float(os.getenv("SCRAPING_DELAY_MAX", 4.0))


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)
    fmt = logging.Formatter("[%(levelname)s] %(message)s")

    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    fh = logging.FileHandler(LOGS_DIR / f"{name}.log", encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger


def random_delay():
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))


def with_retry(max_retries: int = MAX_RETRIES, backoff: float = 2.0):
    """Decorator: retry on exception with exponential backoff."""
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            logger = get_logger(fn.__module__)
            for attempt in range(1, max_retries + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    wait = backoff ** attempt
                    logger.warning(f"Attempt {attempt}/{max_retries} failed: {e}. Retrying in {wait:.1f}s.")
                    if attempt == max_retries:
                        logger.error(f"All {max_retries} attempts failed for {fn.__name__}.")
                        raise
                    time.sleep(wait)
        return wrapper
    return decorator
