from pathlib import Path

import sqlalchemy

# IMDb's files and the database built from them live outside the repository.
DEFAULT_DATA_DIR = Path.home() / "datasets" / "imdb"


def db_path_for_sqlite(db_filename="IM.db", data_dir: Path = DEFAULT_DATA_DIR) -> Path:
    return Path(data_dir) / db_filename


def get_sqlite_engine(
    db_filename="IM.db", data_dir: Path = DEFAULT_DATA_DIR
) -> sqlalchemy.Engine:
    absolute_path = db_path_for_sqlite(db_filename, data_dir)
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
