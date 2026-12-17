import gzip

import sqlalchemy
from sqlalchemy.orm import Session

from .. import imdb_non_commercial_orm_models as imdb_orm
from .. import load

FILES = {
    "title.basics.tsv.gz": [
        "tconst\ttitleType\tprimaryTitle\toriginalTitle\tisAdult\tstartYear\tendYear\truntimeMinutes\tgenres",
        "tt0000001\tmovie\tFirst Example\tFirst Example\t0\t1950\t\\N\t90\tDrama",
        "tt0000002\ttvSeries\tSecond Example\tSecond Example\t0\t1960\t1965\t30\tComedy",
    ],
    "name.basics.tsv.gz": [
        "nconst\tprimaryName\tbirthYear\tdeathYear\tprimaryProfession\tknownForTitles",
        "nm0000001\tAda Example\t1920\t\\N\tactress\ttt0000001",
    ],
    "title.principals.tsv.gz": [
        "tconst\tordering\tnconst\tcategory\tjob\tcharacters",
        "tt0000001\t1\tnm0000001\tactress\t\\N\t\\N",
        "tt0000001\t2\tnm0000009\tactor\t\\N\t\\N",
        "tt0000009\t1\tnm0000001\tactress\t\\N\t\\N",
    ],
}


def write_files(directory, files=FILES):
    for name, lines in files.items():
        with gzip.open(directory / name, "wt", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


def counts(engine):
    with Session(engine) as session:
        return {
            "titles": session.query(imdb_orm.TitleBasics).count(),
            "names": session.query(imdb_orm.NameBasics).count(),
            "principals": session.query(imdb_orm.TitlePrincipals).count(),
        }


def test_load_all_files(tmp_path):
    write_files(tmp_path)
    engine = sqlalchemy.create_engine(f"sqlite:///{tmp_path / 'IM.db'}")
    load.load_all(tmp_path, engine, filter_missing_keys=False)
    assert counts(engine) == {"titles": 2, "names": 1, "principals": 3}
    with Session(engine) as session:
        series = session.get(imdb_orm.TitleBasics, 2)
        assert (series.primaryTitle, series.titleType) == (
            "Second Example",
            "tv series",
        )


def test_load_filters_rows_with_missing_keys(tmp_path):
    write_files(tmp_path)
    engine = sqlalchemy.create_engine(f"sqlite:///{tmp_path / 'IM.db'}")
    load.load_all(tmp_path, engine, filter_missing_keys=True)
    assert counts(engine)["principals"] == 1


def test_load_skips_missing_files_and_starts_afresh(tmp_path):
    write_files(tmp_path, {"title.basics.tsv.gz": FILES["title.basics.tsv.gz"]})
    engine = sqlalchemy.create_engine(f"sqlite:///{tmp_path / 'IM.db'}")
    load.load_all(tmp_path, engine, filter_missing_keys=False)
    load.load_all(tmp_path, engine, filter_missing_keys=False)
    assert counts(engine) == {"titles": 2, "names": 0, "principals": 0}


def test_load_blocks_smaller_than_the_file(tmp_path):
    write_files(tmp_path)
    engine = sqlalchemy.create_engine(f"sqlite:///{tmp_path / 'IM.db'}")
    load.load_all(tmp_path, engine, filter_missing_keys=False, block_size=1)
    assert counts(engine) == {"titles": 2, "names": 1, "principals": 3}
