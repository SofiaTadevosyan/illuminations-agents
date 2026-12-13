"""Shared helpers: project paths, logging, polite HTTP (<= 2 requests/s, back-off)."""
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
LOG = ROOT / "logs" / "downloader.log"
_session = requests.Session()
_last = [0.0]


def log(msg):
    line = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def get(url, retries=3, timeout=60):
    """GET with rate limit. Retries network errors, 429 and 5xx only; returns response or None."""
    r = None
    for attempt in range(retries):
        time.sleep(max(0.0, 0.55 - (time.time() - _last[0])))
        _last[0] = time.time()
        try:
            r = _session.get(url, timeout=timeout)
            if r.status_code == 200:
                return r
            log(f"HTTP {r.status_code} (attempt {attempt + 1}) {url}")
            if r.status_code != 429 and r.status_code < 500:
                return r
        except requests.RequestException as e:
            r = None
            log(f"ERROR {type(e).__name__}: {e} (attempt {attempt + 1}) {url}")
        if attempt < retries - 1:
            time.sleep(2 ** (attempt + 1))
    return r
