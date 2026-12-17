# Non-Commercial Cinema Graph Experiment

An experiment in building a graph of films and the people who made them from
IMDb's [non-commercial datasets](https://developer.imdb.com/non-commercial-datasets/),
using [Art Graph](https://github.com/newexo/artist-graph). Titles and people
become the nodes of an Art Graph professional graph, with an edge between a
person and each title they worked on.

**The data is for personal and non-commercial use only.** IMDb licenses these
datasets on that condition, and this project must not be used for anything
else. The datasets are not part of this repository: they are downloaded
separately, and their location is given to the tools when they run.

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
