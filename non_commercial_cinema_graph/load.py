"""Load IMDb's non-commercial files into a database, a block of rows at a time."""

import gzip
import logging
import time
from pathlib import Path

import sqlalchemy
from sqlalchemy import exc
from sqlalchemy.orm import Session

from . import imdb_non_commercial_orm_models as imdb_orm
from . import locations, utils
from .block_fetcher import get_block_fetcher
from .line_infos import LineInfos

BLOCK_SIZE = 10000
# How many blocks to write between progress logs.
LOG_EVERY_BLOCKS = 10

logger = logging.getLogger(__name__)


def import_file(
    path: Path,
    engine: sqlalchemy.Engine,
    filter_missing_keys: bool,
    block_size: int = BLOCK_SIZE,
):
    """Load one ``.tsv.gz`` file into the table named after it.

    A database error stops the file, rolls back its open block, and is logged;
    the blocks already committed stay.
    """
    logger.info(f"begin processing file {path}")
    iterations = processed_count = inserted_count = 0
    with gzip.GzipFile(path, "rb") as gz_file, Session(bind=engine) as session:
        headers = utils.process_tsv_gz_line(gz_file.readline())
        table_name = utils.table_name_from_file(Path(path).name)
        infos = LineInfos(gz_file, headers)
        fetcher = get_block_fetcher(
            table_name, headers, session, infos, block_size, logger, filter_missing_keys
        )
        logger.debug(f"headers of file {path}: {','.join(headers)}")
        try:
            for count, block in fetcher.fetch_block(gz_file):
                iterations += 1
                processed_count += count
                inserted_count += len(block)
                if iterations % LOG_EVERY_BLOCKS == 0:
                    logger.info(
                        f"processing file {path}: {processed_count} entries processed, "
                        f"{inserted_count} inserted"
                    )
                session.add_all(block)
                session.commit()
        except exc.SQLAlchemyError:
            logger.exception(f"error processing data on table {table_name}")
            session.rollback()
        finally:
            logger.info(
                f"processed file {path}: {processed_count} entries processed, "
                f"{inserted_count} inserted"
            )


def load_all(
    data_dir: Path,
    engine: sqlalchemy.Engine,
    filter_missing_keys: bool,
    block_size: int = BLOCK_SIZE,
):
    """Rebuild every table, loading each of IMDb's files found in ``data_dir``.

    The tables are dropped first, so a load always starts afresh. Files are
    loaded in ``locations.imdb_files`` order: names and titles before the files
    whose rows refer to them, which ``filter_missing_keys`` relies on.
    """
    t0 = time.time()
    imdb_orm.Base.metadata.drop_all(bind=engine)
    imdb_orm.Base.metadata.create_all(bind=engine)
    for name in locations.imdb_files:
        path = Path(data_dir) / name
        if not path.is_file():
            logger.info(f"skipping missing file {path}")
            continue
        t1 = time.time()
        import_file(path, engine, filter_missing_keys, block_size)
        minutes = (time.time() - t1) / 60
        logger.info(f"total time for file {path}: {minutes:.2f} minutes")
    logger.info(f"total time: {(time.time() - t0) / 60:.2f} minutes")
