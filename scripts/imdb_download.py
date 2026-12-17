"""Download IMDb's non-commercial dataset files.

The files are for personal and non-commercial use only. Read the README, and
IMDb's terms it links to, before downloading.
"""

import argparse
import logging
from pathlib import Path

from non_commercial_cinema_graph import download, locations


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=locations.DEFAULT_DATA_DIR,
        help=f"Where to put the files (default: {locations.DEFAULT_DATA_DIR}).",
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    download.download_all(args.data_dir)


if __name__ == "__main__":
    main()
