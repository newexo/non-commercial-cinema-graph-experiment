"""Download IMDb's non-commercial files, resuming partial downloads.

The files are published at ``BASE_URL`` for personal and non-commercial use
only. See the README.
"""

import logging
from pathlib import Path

import requests

from . import locations

BASE_URL = "https://datasets.imdbws.com/"
CHUNK_SIZE = 1 << 20
# Connect timeout, and the longest wait for the next bytes. A stalled
# connection raises instead of hanging, and the next attempt resumes.
TIMEOUT = (30, 60)
ATTEMPTS = 20
USER_AGENT = "non-commercial-cinema-graph-experiment"

logger = logging.getLogger(__name__)


class IncompleteDownload(Exception):
    pass


def _sidecar(dest: Path, suffix: str) -> Path:
    return dest.with_name(dest.name + suffix)


def download_file(
    url: str,
    dest: Path,
    session,
    chunk_size: int = CHUNK_SIZE,
    timeout=TIMEOUT,
) -> Path:
    """Download ``url`` to ``dest``, resuming ``dest.part`` if it is there.

    A partial download keeps the ``Last-Modified`` date it started from in
    ``dest.last-modified``. It resumes only while the server still has that
    version; if the file has been refreshed since, it starts again. A file that
    already exists at ``dest`` is left alone. The finished file must be the
    size the server reported, or ``IncompleteDownload`` is raised.
    """
    dest = Path(dest)
    if dest.exists():
        logger.info(f"{dest} already exists")
        return dest
    part = _sidecar(dest, ".part")
    stamp = _sidecar(dest, ".last-modified")

    head = session.head(url, timeout=timeout, allow_redirects=True)
    head.raise_for_status()
    size = int(head.headers["Content-Length"])
    last_modified = head.headers.get("Last-Modified")

    headers = {}
    offset = part.stat().st_size if part.exists() else 0
    if offset and stamp.exists():
        headers = {"Range": f"bytes={offset}-", "If-Range": stamp.read_text()}
    if last_modified and not headers:
        stamp.write_text(last_modified)

    with session.get(url, headers=headers, stream=True, timeout=timeout) as response:
        response.raise_for_status()
        if response.status_code == 206:
            mode = "ab"
            logger.info(f"resuming {url} at {offset} of {size} bytes")
        else:
            mode, offset = "wb", 0
            if last_modified:
                stamp.write_text(last_modified)
            logger.info(f"downloading {url}, {size} bytes")
        with open(part, mode) as f:
            for chunk in response.iter_content(chunk_size):
                f.write(chunk)

    got = part.stat().st_size
    if got != size:
        raise IncompleteDownload(f"{url}: {got} of {size} bytes")
    part.rename(dest)
    stamp.unlink(missing_ok=True)
    logger.info(f"downloaded {dest}")
    return dest


def download_all(
    data_dir: Path = locations.DEFAULT_DATA_DIR,
    session=None,
    files=None,
    attempts: int = ATTEMPTS,
    chunk_size: int = CHUNK_SIZE,
):
    """Download each file to ``data_dir``, retrying a failed one up to ``attempts``."""
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    if session is None:
        session = requests.Session()
        session.headers["User-Agent"] = USER_AGENT
    for name in files or locations.imdb_files:
        for attempt in range(1, attempts + 1):
            try:
                download_file(BASE_URL + name, data_dir / name, session, chunk_size)
                break
            except (requests.RequestException, IncompleteDownload) as e:
                logger.warning(f"attempt {attempt} of {attempts} for {name}: {e}")
                if attempt == attempts:
                    raise
