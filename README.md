# Non-Commercial Cinema Graph Experiment

An experiment in building a graph of films and the people who made them from
IMDb's [non-commercial datasets](https://data.imdb.com/non-commercial-datasets/),
using [Art Graph](https://github.com/newexo/artist-graph). Titles and people
become the nodes of an Art Graph professional graph, with an edge between a
person and each title they worked on.

Information courtesy of IMDb (https://www.imdb.com). Used with permission.

## Terms of use

**The data is for personal and non-commercial use only.** The project, and
anything built with it, works under these conditions:

- IMDb's [conditions for using its data](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX):
  the data may not be "altered/republished/resold/repurposed to create any
  kind of online/offline database of movie information (except for individual
  personal use)", and the credit line above is required. IMDb may withdraw
  permission at any time.
- The datasets' [own page](https://data.imdb.com/non-commercial-datasets/),
  which allows holding local copies, and IMDb's
  [Conditions of Use](https://www.imdb.com/conditions).
- **No IMDb data in this repository.** Each person downloads their own copy,
  and the database built from it stays on their machine.
- **No requests to IMDb's web pages,** by this project or any library it uses.
  The data comes only from the dataset files.

This project and its authors are not affiliated with IMDb; see
[DISCLAIMER.md](DISCLAIMER.md).

## Getting the data

The files are downloaded to `~/datasets/imdb/` by default, outside the
repository. Both scripts take `--data-dir` to use another directory.

```bash
python scripts/imdb_download.py
python scripts/imdb_load.py --filter-missing-keys
```

`imdb_download.py` fetches the seven files from `https://datasets.imdbws.com/`,
which IMDb refreshes daily. An interrupted download resumes where it stopped,
unless IMDb has published a newer file since, in which case it starts again.
Files already downloaded are skipped; delete one to fetch it again.

`imdb_load.py` rebuilds a SQLite database, `IM.db` in the data directory,
loading 10,000 rows at a time and logging its progress and timings. Every
table is dropped first, so each run starts afresh. `--filter-missing-keys`
drops rows that refer to a title or person missing from the files.

On a laptop, loading all seven files took about 100 minutes and gave a 10 GB
database; memory use stays small.

## Building the famous graph

The famous graph links people to the films they were billed first or second
in, counting only films that are not adult films, rated 6.0 or more, with at
least 10,000 votes. It is built from the loaded database:

```bash
python scripts/imdb_famous_graph.py --output ~/datasets/imdb/famous.jsonl
```

The script prints a summary and, with `--output`, saves the graph in
art-graph's JSON Lines format, which `art_graph.cinegraph.graph_io.load` reads
back. It takes the same `--data-dir`, `--db-name` and `--db-uri` options as
`imdb_load.py`, and `--top` sets how many people the summary lists.

From the files of 16 December 2026, it took about 15 seconds and gave:

```
7,223 people, 9,534 films, 18,541 edges
1,453 connected pieces; the largest has 11,653 of 16,757 nodes (69.5%)
```

The saved graph holds only IDs; names and titles are looked up in the
database, for example with `name_lookup`.

## Edge weights

`weights.py` weights the edges of a graph built by `imdb_tsv`, whose edges
carry each person's roles and their billing, the `ordering` in
`title.principals`. A person credited more than once on a title keeps their
best billing.

- `weight_by_murdock_billing` ranks each title's actors by billing and
  weights them with art-graph's `fame.weight_by_edge_order`, an exponential
  decay at the rate fitted by Murdock (1962) to the primacy effect in free
  recall (https://doi.org/10.1037/h0045106). A title's acting weights sum to
  1, and every other credit gets 0.
- `weight_credit_order` is the older curve, `tanh((1 - ordering) / 3) + 1`,
  with billing capped at 10.

The famous graph's edges carry no roles or billing, so these weights do not
apply to it.

## Setup

```bash
conda create -n imdb-graph python=3.12
conda activate imdb-graph
pip install poetry==2.5.1
poetry install
```

## Development

`make check` runs the formatting check, the linter and the tests, as CI does.
`make format` fixes formatting and import order. The other targets, and the
conventions they enforce, come from [the template](https://github.com/newexo/template)
this project was created from; its README explains them.
