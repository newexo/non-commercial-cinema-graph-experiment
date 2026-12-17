"""Load IMDb's non-commercial dataset files into a database.

Every table is dropped and rebuilt, so each run starts afresh.
"""

import argparse
import logging
from pathlib import Path

import sqlalchemy

from non_commercial_cinema_graph import load, locations


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=locations.DEFAULT_DATA_DIR,
        help=f"Where the files are (default: {locations.DEFAULT_DATA_DIR}).",
    )
    parser.add_argument(
        "--db-name",
        default="IM.db",
        help="SQLite database file, in the data directory (default: IM.db).",
    )
    parser.add_argument(
        "--db-uri", help="A database URI to use instead of the SQLite file."
    )
    parser.add_argument(
        "--filter-missing-keys",
        action="store_true",
        help="Drop rows whose title or person is not in the loaded files.",
    )
    parser.add_argument("--debug", action="store_true", help="Log every SQL statement.")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    if args.debug:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.DEBUG)
    if args.db_uri:
        engine = sqlalchemy.create_engine(args.db_uri)
    else:
        engine = locations.get_sqlite_engine(args.db_name, args.data_dir)
    load.load_all(args.data_dir, engine, args.filter_missing_keys)


if __name__ == "__main__":
    main()
