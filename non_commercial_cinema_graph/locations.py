from pathlib import Path

import sqlalchemy

from . import directories


def db_path_for_sqlite(db_filename="IM.db") -> Path:
    return directories.data(db_filename)


def get_sqlite_engine(db_filename="IM.db") -> sqlalchemy.Engine:
    absolute_path = db_path_for_sqlite(db_filename=db_filename)
    return sqlalchemy.create_engine(f"sqlite:///{absolute_path}")


imdb_files = [
    "name.basics.tsv.gz",
    "title.basics.tsv.gz",
    "title.ratings.tsv.gz",
    "title.principals.tsv.gz",
    "title.akas.tsv.gz",
    "title.crew.tsv.gz",
    "title.episode.tsv.gz",
]
