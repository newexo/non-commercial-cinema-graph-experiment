import logging

import pytest

from .. import block_fetcher, key_validator
from .. import imdb_non_commercial_orm_models as imdb_orm

logger = logging.getLogger(__name__)

RATINGS_HEADERS = ["tconst", "averageRating", "numVotes"]
PRINCIPALS_HEADERS = ["tconst", "ordering", "nconst", "category", "job", "characters"]
AKAS_HEADERS = [
    "titleId",
    "ordering",
    "title",
    "region",
    "language",
    "types",
    "attributes",
    "isOriginalTitle",
]


def ratings_lines(tconsts):
    return [f"tt{t:07d}\t5.5\t{100 * t}\n".encode() for t in tconsts]


@pytest.fixture
def titles_and_names(session):
    """Titles 1 and 2 and person 10 are loaded; nothing else is."""
    session.add_all(
        [
            imdb_orm.TitleBasics(tconst=1),
            imdb_orm.TitleBasics(tconst=2),
            imdb_orm.NameBasics(nconst=10),
        ]
    )
    session.commit()
    return session


def fetch(table_name, headers, lines, session, block_size, filter_missing_keys):
    fetcher = block_fetcher.get_block_fetcher(
        table_name,
        headers,
        session,
        infos=None,
        block_size=block_size,
        logger=logger,
        filter_missing_keys=filter_missing_keys,
    )
    return list(fetcher.fetch_block(iter(lines)))


def test_missing_tconst(titles_and_names):
    assert key_validator.missing_tconst([1, 3, 2, 4], titles_and_names) == {3, 4}
    assert titles_and_names.query(imdb_orm.TConstTemp).count() == 0


def test_missing_nconst(titles_and_names):
    assert key_validator.missing_nconst([10, 11], titles_and_names) == {11}
    assert titles_and_names.query(imdb_orm.NConstTemp).count() == 0


def test_fetch_block_splits_into_blocks(session):
    blocks = fetch(
        "title_ratings", RATINGS_HEADERS, ratings_lines(range(1, 6)), session, 2, False
    )
    assert [count for count, _ in blocks] == [2, 2, 1]
    rows = [row for _, block in blocks for row in block]
    assert all(isinstance(row, imdb_orm.TitleRatings) for row in rows)
    assert [(r.tconst, r.averageRating, r.numVotes) for r in rows] == [
        (t, 5.5, 100 * t) for t in range(1, 6)
    ]


def test_fetch_block_of_nothing(session):
    assert fetch("title_ratings", RATINGS_HEADERS, [], session, 2, False) == []


def test_unfiltered_keeps_rows_for_missing_titles(titles_and_names):
    blocks = fetch(
        "title_ratings",
        RATINGS_HEADERS,
        ratings_lines([1, 3]),
        titles_and_names,
        10,
        False,
    )
    assert [r.tconst for _, block in blocks for r in block] == [1, 3]


def test_filtered_drops_rows_for_missing_titles(titles_and_names):
    blocks = fetch(
        "title_ratings",
        RATINGS_HEADERS,
        ratings_lines([1, 3, 2]),
        titles_and_names,
        10,
        True,
    )
    ((count, block),) = blocks
    assert count == 3
    assert [r.tconst for r in block] == [1, 2]


def test_filtered_principals_need_title_and_person(titles_and_names):
    lines = [
        b"tt0000001\t1\tnm0000010\tactor\t\\N\t\\N\n",
        b"tt0000001\t2\tnm0000011\tactor\t\\N\t\\N\n",
        b"tt0000003\t1\tnm0000010\tactor\t\\N\t\\N\n",
    ]
    ((count, block),) = fetch(
        "title_principals", PRINCIPALS_HEADERS, lines, titles_and_names, 10, True
    )
    assert count == 3
    assert [(r.tconst, r.nconst) for r in block] == [(1, 10)]


def test_filtered_akas_need_title(titles_and_names):
    lines = [
        b"tt0000002\t1\tA title\tUS\ten\t\\N\t\\N\t0\n",
        b"tt0000005\t1\tAnother\tUS\ten\t\\N\t\\N\t0\n",
    ]
    ((count, block),) = fetch(
        "title_akas", AKAS_HEADERS, lines, titles_and_names, 10, True
    )
    assert count == 2
    assert [r.titleId for r in block] == [2]


@pytest.mark.parametrize(
    "table_name, filter_missing_keys, expected",
    [
        ("title_basics", True, block_fetcher.BlockProcessor),
        ("name_basics", True, block_fetcher.BlockProcessor),
        ("title_ratings", False, block_fetcher.BlockProcessor),
        ("title_ratings", True, block_fetcher.BlockValidatorWithTitles),
        ("title_principals", True, block_fetcher.BlockValidatorTitlePrincipals),
        ("title_akas", True, block_fetcher.BlockValidatorTitleAkas),
    ],
)
def test_get_block_fetcher_chooses_processor(
    session, table_name, filter_missing_keys, expected
):
    fetcher = block_fetcher.get_block_fetcher(
        table_name, [], session, None, 10, logger, filter_missing_keys
    )
    assert type(fetcher.block_processor) is expected
