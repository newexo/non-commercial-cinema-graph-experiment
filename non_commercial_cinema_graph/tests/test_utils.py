import pytest

from .. import (
    imdb_non_commercial_pydantic_models as imdb_pyd,
)
from .. import (
    utils,
)


@pytest.fixture
def title_principals_line() -> bytes:
    return b'tt0000001\t1\tnm0900001\tself\t\\N\t["Self"]\n'


@pytest.fixture
def title_principals_headers() -> list[str]:
    return ["tconst", "ordering", "nconst", "category", "job", "characters"]


@pytest.fixture
def title_principals_line_parts() -> list[str]:
    return ["tt0000001", "1", "nm0900001", "self", "\\N", '["Self"]']


@pytest.fixture
def title_principals_line_raw_info() -> dict:
    return {
        "tconst": "tt0000001",
        "ordering": "1",
        "nconst": "nm0900001",
        "category": "self",
        "job": None,
        "characters": '["Self"]',
    }


def test_process_tsv_gz_line(title_principals_line, title_principals_line_parts):
    # header of title principals
    line = b"tconst\tordering\tnconst\tcategory\tjob\tcharacters\n"
    expected = ["tconst", "ordering", "nconst", "category", "job", "characters"]
    actual = utils.process_tsv_gz_line(line)
    assert actual == expected

    # a typical line from title principals
    expected = title_principals_line_parts
    actual = utils.process_tsv_gz_line(title_principals_line)
    assert actual == expected


def test_tsv_gz_line_info(
    title_principals_line_parts,
    title_principals_headers,
    title_principals_line_raw_info,
):
    expected = title_principals_line_raw_info
    actual = utils.tsv_line_info(title_principals_line_parts, title_principals_headers)
    assert actual == expected


def test_process_line_info(title_principals_line_raw_info):
    info = title_principals_line_raw_info
    table_name = "title_principals"
    pyd_cls = imdb_pyd.NAME2PYD[table_name]
    pyd = pyd_cls(**info)
    expected = {
        "tconst": 1,
        "ordering": 1,
        "nconst": 900001,
        "category": "self",
        "job": None,
        "characters": '["Self"]',
    }
    actual = dict(pyd)
    assert actual == expected


def test_name_basics():
    table_name = "name_basics"
    header_line = b"nconst\tprimaryName\tbirthYear\tdeathYear\tprimaryProfession\tknownForTitles\n"
    expected = [
        "nconst",
        "primaryName",
        "birthYear",
        "deathYear",
        "primaryProfession",
        "knownForTitles",
    ]
    headers = utils.process_tsv_gz_line(header_line)
    assert headers == expected

    line = b"nm0000001\tAda Example\t1901\t1970\tactor,producer\ttt0100001,tt0100002,tt0100003,tt0100004\n"
    info = utils.line2info(line, headers)
    pyd_cls = imdb_pyd.NAME2PYD[table_name]
    pyd = pyd_cls(**info)
    actual = dict(pyd)
    expected = {
        "nconst": 1,
        "primaryName": "Ada Example",
        "birthYear": 1901,
        "deathYear": 1970,
        "primaryProfession": "actor,producer",
        "knownForTitles": "0100001,0100002,0100003,0100004",
    }
    assert actual == expected


def test_title_akas():
    table_name = "title_akas"
    header_line = b"titleId\tordering\ttitle\tregion\tlanguage\ttypes\tattributes\tisOriginalTitle\n"
    expected = [
        "titleId",
        "ordering",
        "title",
        "region",
        "language",
        "types",
        "attributes",
        "isOriginalTitle",
    ]
    headers = utils.process_tsv_gz_line(header_line)
    assert headers == expected

    line = b"tt0000001\t1\tExample Title\t\\N\t\\N\toriginal\t\\N\t1\n"
    info = utils.line2info(line, headers)
    pyd_cls = imdb_pyd.NAME2PYD[table_name]
    pyd = pyd_cls(**info)
    actual = dict(pyd)
    expected = {
        "titleId": 1,
        "ordering": 1,
        "title": "Example Title",
        "region": None,
        "language": None,
        "types": "original",
        "attributes": None,
        "isOriginalTitle": True,
    }
    assert actual == expected

    line = b"tt0000001\t2\tExample Title\tDE\t\\N\t\\N\tliteral title\t0\n"
    info = utils.line2info(line, headers)
    pyd_cls = imdb_pyd.NAME2PYD[table_name]
    pyd = pyd_cls(**info)
    actual = dict(pyd)
    expected = {
        "titleId": 1,
        "ordering": 2,
        "title": "Example Title",
        "region": "DE",
        "language": None,
        "types": None,
        "attributes": "literal title",
        "isOriginalTitle": False,
    }
    assert actual == expected


def test_title_basics():
    table_name = "title_basics"
    header_line = b"tconst\ttitleType\tprimaryTitle\toriginalTitle\tisAdult\tstartYear\tendYear\truntimeMinutes\tgenres\n"
    expected = [
        "tconst",
        "titleType",
        "primaryTitle",
        "originalTitle",
        "isAdult",
        "startYear",
        "endYear",
        "runtimeMinutes",
        "genres",
    ]
    headers = utils.process_tsv_gz_line(header_line)
    assert headers == expected

    line = b"tt0000001\tshort\tExample Title\tExample Title\t0\t1905\t\\N\t1\tDocumentary,Short\n"
    info = utils.line2info(line, headers)
    pyd_cls = imdb_pyd.NAME2PYD[table_name]
    pyd = pyd_cls(**info)
    actual = dict(pyd)
    expected = {
        "tconst": 1,
        "titleType": "short",
        "primaryTitle": "Example Title",
        "originalTitle": "Example Title",
        "isAdult": False,
        "startYear": 1905,
        "endYear": None,
        "runtimeMinutes": 1,
        "genres": "Documentary,Short",
    }
    assert actual == expected


def test_title_crew():
    table_name = "title_crew"
    header_line = b"tconst\tdirectors\twriters\n"
    expected = ["tconst", "directors", "writers"]
    headers = utils.process_tsv_gz_line(header_line)
    assert headers == expected

    line = b"tt0000001\tnm0900002\t\\N\n"
    info = utils.line2info(line, headers)
    pyd_cls = imdb_pyd.NAME2PYD[table_name]
    pyd = pyd_cls(**info)
    actual = dict(pyd)
    expected = {"tconst": 1, "directors": "0900002", "writers": None}
    assert actual == expected


def test_title_episode():
    table_name = "title_episode"
    header_name = b"tconst\tparentTconst\tseasonNumber\tepisodeNumber\n"
    expected = ["tconst", "parentTconst", "seasonNumber", "episodeNumber"]
    headers = utils.process_tsv_gz_line(header_name)
    assert headers == expected

    line = b"tt0200002\ttt0200001\t1\t9\n"
    info = utils.line2info(line, headers)
    pyd_cls = imdb_pyd.NAME2PYD[table_name]
    pyd = pyd_cls(**info)
    actual = dict(pyd)
    expected = {
        "tconst": 200002,
        "parentTconst": 200001,
        "seasonNumber": 1,
        "episodeNumber": 9,
    }
    assert actual == expected


def test_title_ratings():
    table_name = "title_ratings"
    header_line = b"tconst\taverageRating\tnumVotes\n"
    expected = ["tconst", "averageRating", "numVotes"]
    headers = utils.process_tsv_gz_line(header_line)
    assert headers == expected

    line = b"tt0000001\t6.1\t1234\n"
    info = utils.line2info(line, headers)
    pyd_cls = imdb_pyd.NAME2PYD[table_name]
    pyd = pyd_cls(**info)
    actual = dict(pyd)
    expected = {"tconst": 1, "averageRating": 6.1, "numVotes": 1234}
    assert actual == expected
