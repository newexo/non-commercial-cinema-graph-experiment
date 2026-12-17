import pytest

from non_commercial_cinema_graph import imdb_ids


@pytest.mark.parametrize(
    "imdb_id, expected",
    [("tt0000001", 1), ("nm0000102", 102), ("tt12345678", 12345678)],
)
def test_id_to_int(imdb_id, expected):
    assert imdb_ids.id_to_int(imdb_id) == expected


@pytest.mark.parametrize(
    "imdb_ids_str, expected",
    [
        ("tt0000001,tt0000002", "0000001,0000002"),
        ("nm0005690,nm0374658", "0005690,0374658"),
        ("tt0000001", "0000001"),
        ("", ""),
        (None, None),
    ],
)
def test_strip_id_prefixes(imdb_ids_str, expected):
    assert imdb_ids.strip_id_prefixes(imdb_ids_str) == expected


@pytest.mark.parametrize(
    "title_type, expected",
    [
        ("tvEpisode", "episode"),
        ("tvMiniSeries", "tv mini series"),
        ("tvSeries", "tv series"),
        ("tvShort", "tv short"),
        ("tvSpecial", "tv special"),
        ("videoGame", "video game"),
        ("movie", "movie"),
        ("short", "short"),
        ("tvMovie", "tvMovie"),
        ("video", "video"),
        (None, None),
    ],
)
def test_title_kind(title_type, expected):
    assert imdb_ids.title_kind(title_type) == expected
