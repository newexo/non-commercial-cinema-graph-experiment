from pathlib import Path

import sqlalchemy

from .. import locations


def test_imdb_files():
    assert set(locations.imdb_files) == {
        "name.basics.tsv.gz",
        "title.akas.tsv.gz",
        "title.basics.tsv.gz",
        "title.crew.tsv.gz",
        "title.episode.tsv.gz",
        "title.principals.tsv.gz",
        "title.ratings.tsv.gz",
    }


def test_default_data_dir_is_outside_the_repository():
    assert locations.DEFAULT_DATA_DIR == Path.home() / "datasets" / "imdb"


def test_db_path_for_sqlite(tmp_path):
    assert locations.db_path_for_sqlite() == locations.DEFAULT_DATA_DIR / "IM.db"
    assert (
        locations.db_path_for_sqlite("foo-bar.db", tmp_path) == tmp_path / "foo-bar.db"
    )


def test_get_sqlite_engine(tmp_path):
    engine = locations.get_sqlite_engine()
    assert isinstance(engine, sqlalchemy.engine.base.Engine)
    assert engine.url.database == str(locations.DEFAULT_DATA_DIR / "IM.db")

    engine = locations.get_sqlite_engine("foo-bar.db", tmp_path)
    assert engine.url.database == str(tmp_path / "foo-bar.db")
