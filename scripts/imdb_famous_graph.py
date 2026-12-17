"""Build the famous graph from a loaded IMDb database, and optionally save it.

Load the database first with ``imdb_load.py``.
"""

import argparse
import logging
import time
from pathlib import Path

import sqlalchemy
from art_graph.cinegraph import graph_io
from sqlalchemy.orm import Session

from non_commercial_cinema_graph import famous, locations


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=locations.DEFAULT_DATA_DIR,
        help=f"Where the database is (default: {locations.DEFAULT_DATA_DIR}).",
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
        "--top", type=int, default=10, help="How many people to list (default: 10)."
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Save the graph here as art-graph JSON Lines, e.g. famous.jsonl.",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    if args.db_uri:
        engine = sqlalchemy.create_engine(args.db_uri)
    else:
        engine = locations.get_sqlite_engine(args.db_name, args.data_dir)
    with Session(engine) as session:
        t0 = time.time()
        g = famous.famous_graph(session)
        logging.info(f"built the famous graph in {time.time() - t0:.1f} seconds")
        print(famous.format_summary(famous.summarize(g, session, args.top)))
    if args.output:
        graph_io.save(g, args.output)
        logging.info(f"saved the graph to {args.output}")


if __name__ == "__main__":
    main()
