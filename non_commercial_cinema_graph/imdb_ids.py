"""Conversions for IMDb identifiers and title types in the non-commercial datasets."""

import re

_ID_PREFIX = re.compile(r"tt|nm")

# IMDb's camel-case title types that read better as words. Others are kept.
_KINDS = {
    "tvEpisode": "episode",
    "tvMiniSeries": "tv mini series",
    "tvSeries": "tv series",
    "tvShort": "tv short",
    "tvSpecial": "tv special",
    "videoGame": "video game",
}


def id_to_int(imdb_id: str) -> int:
    """``"tt0000001"`` or ``"nm0000102"`` as an integer: 1 or 102."""
    return int(imdb_id[2:])


def strip_id_prefixes(imdb_ids: str | None) -> str | None:
    """Drop the ``tt`` and ``nm`` prefixes from a comma-separated list of ids.

    Empty and missing values are returned as they are.
    """
    if not imdb_ids:
        return imdb_ids
    return _ID_PREFIX.sub("", imdb_ids)


def title_kind(title_type: str | None) -> str | None:
    """A title type as a kind, for example ``"tvSeries"`` as ``"tv series"``."""
    return _KINDS.get(title_type, title_type)
