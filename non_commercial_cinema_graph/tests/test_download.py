import pytest
import requests

from .. import download

URL = "https://example.invalid/title.ratings.tsv.gz"


class FakeResponse:
    def __init__(self, status_code, body=b"", headers=None, fail_after=None):
        self.status_code = status_code
        self.body = body
        self.headers = headers or {}
        self.fail_after = fail_after

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))

    def iter_content(self, chunk_size):
        sent = 0
        for i in range(0, len(self.body), chunk_size):
            chunk = self.body[i : i + chunk_size]
            if self.fail_after is not None and sent + len(chunk) > self.fail_after:
                yield chunk[: self.fail_after - sent]
                raise requests.ConnectionError("connection dropped")
            sent += len(chunk)
            yield chunk


class FakeServer:
    """Serves one file, honouring Range and If-Range like datasets.imdbws.com."""

    def __init__(self, content, last_modified="Wed, 16 Dec 2026 12:00:00 GMT"):
        self.content = content
        self.last_modified = last_modified
        self.drop_next_after = None
        self.requests = []

    def head(self, url, timeout=None, allow_redirects=True):
        return FakeResponse(
            200,
            headers={
                "Content-Length": str(len(self.content)),
                "Last-Modified": self.last_modified,
            },
        )

    def get(self, url, headers=None, stream=False, timeout=None):
        headers = headers or {}
        self.requests.append(headers)
        fail_after, self.drop_next_after = self.drop_next_after, None
        range_ = headers.get("Range")
        if range_ and headers.get("If-Range") == self.last_modified:
            start = int(range_.removeprefix("bytes=").rstrip("-"))
            return FakeResponse(206, self.content[start:], fail_after=fail_after)
        return FakeResponse(200, self.content, fail_after=fail_after)


CONTENT = bytes(range(256)) * 40


def test_downloads_a_file(tmp_path):
    dest = tmp_path / "title.ratings.tsv.gz"
    download.download_file(URL, dest, FakeServer(CONTENT), chunk_size=100)
    assert dest.read_bytes() == CONTENT
    assert not (tmp_path / "title.ratings.tsv.gz.part").exists()


def test_a_dropped_connection_leaves_a_partial_file(tmp_path):
    server = FakeServer(CONTENT)
    server.drop_next_after = 3000
    dest = tmp_path / "title.ratings.tsv.gz"
    with pytest.raises(requests.ConnectionError):
        download.download_file(URL, dest, server, chunk_size=100)
    assert not dest.exists()
    assert (tmp_path / "title.ratings.tsv.gz.part").stat().st_size == 3000


def test_resumes_a_partial_file(tmp_path):
    server = FakeServer(CONTENT)
    dest = tmp_path / "title.ratings.tsv.gz"
    (tmp_path / "title.ratings.tsv.gz.part").write_bytes(CONTENT[:3000])
    (tmp_path / "title.ratings.tsv.gz.last-modified").write_text(server.last_modified)
    download.download_file(URL, dest, server, chunk_size=100)
    assert dest.read_bytes() == CONTENT
    assert server.requests[-1]["Range"] == "bytes=3000-"
    assert not (tmp_path / "title.ratings.tsv.gz.last-modified").exists()


def test_restarts_a_partial_file_of_unknown_date(tmp_path):
    server = FakeServer(CONTENT)
    dest = tmp_path / "title.ratings.tsv.gz"
    (tmp_path / "title.ratings.tsv.gz.part").write_bytes(b"x" * 3000)
    download.download_file(URL, dest, server, chunk_size=100)
    assert dest.read_bytes() == CONTENT
    assert "Range" not in server.requests[-1]


def test_restarts_when_the_file_changed_since_the_partial_download(tmp_path):
    server = FakeServer(CONTENT, last_modified="Thu, 17 Dec 2026 00:00:00 GMT")
    dest = tmp_path / "title.ratings.tsv.gz"
    (tmp_path / "title.ratings.tsv.gz.part").write_bytes(b"x" * 3000)
    (tmp_path / "title.ratings.tsv.gz.last-modified").write_text(
        "Wed, 16 Dec 2026 12:00:00 GMT"
    )
    download.download_file(URL, dest, server, chunk_size=100)
    assert dest.read_bytes() == CONTENT


def test_rejects_a_file_of_the_wrong_size(tmp_path):
    server = FakeServer(CONTENT)
    server.head = lambda *a, **k: FakeResponse(
        200,
        headers={
            "Content-Length": str(len(CONTENT) + 1),
            "Last-Modified": server.last_modified,
        },
    )
    dest = tmp_path / "title.ratings.tsv.gz"
    with pytest.raises(download.IncompleteDownload):
        download.download_file(URL, dest, server, chunk_size=100)
    assert not dest.exists()


def test_skips_a_file_already_downloaded(tmp_path):
    server = FakeServer(CONTENT)
    dest = tmp_path / "title.ratings.tsv.gz"
    dest.write_bytes(b"already here")
    download.download_file(URL, dest, server)
    assert dest.read_bytes() == b"already here"
    assert server.requests == []


def test_download_all_retries_until_complete(tmp_path):
    server = FakeServer(CONTENT)
    server.drop_next_after = 1000
    download.download_all(
        tmp_path, server, files=["title.ratings.tsv.gz"], attempts=3, chunk_size=100
    )
    assert (tmp_path / "title.ratings.tsv.gz").read_bytes() == CONTENT
    assert server.requests[-1]["Range"] == "bytes=1000-"


def test_download_all_gives_up_after_its_attempts(tmp_path):
    server = FakeServer(CONTENT)
    original_get = server.get

    def always_drop(*args, **kwargs):
        server.drop_next_after = 0
        return original_get(*args, **kwargs)

    server.get = always_drop
    with pytest.raises(requests.ConnectionError):
        download.download_all(
            tmp_path, server, files=["title.ratings.tsv.gz"], attempts=2, chunk_size=100
        )
    assert len(server.requests) == 2
