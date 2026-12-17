"""Synthetic rows in the shape pandas reads from IMDb's TSV files.

Every name, title and number is invented. Rows refer to people and titles
that are missing on purpose, so the graph builders' skipping is exercised.
"""

import networkx as nx

from .. import imdb_tsv

NAMES = [
    {
        "nconst": "nm0000001",
        "primaryName": "Ada Lark",
        "birthYear": "1900",
        "deathYear": "1980",
        "primaryProfession": "soundtrack,actor",
        "knownForTitles": "tt0000101,tt0000102",
    },
    {
        "nconst": "nm0000002",
        "primaryName": "Bea Moss",
        "birthYear": "1920",
        "deathYear": "2010",
        "primaryProfession": "actress,soundtrack",
        "knownForTitles": "tt0000104",
    },
    {
        "nconst": "nm0000003",
        "primaryName": "Cy Fern",
        "birthYear": "1930",
        "deathYear": "\\N",
        "primaryProfession": "actress,producer",
        "knownForTitles": "\\N",
    },
    {
        "nconst": "nm0000004",
        "primaryName": "Dee Holt",
        "birthYear": "1895",
        "deathYear": "1975",
        "primaryProfession": "director,writer,actor",
        "knownForTitles": "tt0000101",
    },
]

BASICS = [
    {
        "tconst": "tt0000101",
        "titleType": "movie",
        "primaryTitle": "First Film",
        "originalTitle": "First Film",
        "isAdult": 0,
        "startYear": "1950",
        "endYear": "\\N",
        "runtimeMinutes": "100",
        "genres": "Comedy,Musical",
    },
    {
        "tconst": "tt0000102",
        "titleType": "movie",
        "primaryTitle": "Second Film",
        "originalTitle": "Second Film",
        "isAdult": 0,
        "startYear": "1955",
        "endYear": "\\N",
        "runtimeMinutes": "95",
        "genres": "Drama",
    },
    {
        "tconst": "tt0000103",
        "titleType": "movie",
        "primaryTitle": "Third Film",
        "originalTitle": "Third Film",
        "isAdult": 0,
        "startYear": "1960",
        "endYear": "\\N",
        "runtimeMinutes": "120",
        "genres": "Drama,Romance",
    },
    {
        "tconst": "tt0000104",
        "titleType": "movie",
        "primaryTitle": "Fourth Film",
        "originalTitle": "Fourth Film",
        "isAdult": 0,
        "startYear": "1990",
        "endYear": "\\N",
        "runtimeMinutes": "110",
        "genres": "Comedy,Drama",
    },
]

# tt0000199 is not among the titles, so its rating is ignored.
RATINGS = [
    {"tconst": "tt0000101", "averageRating": 6.9, "numVotes": 1000},
    {"tconst": "tt0000102", "averageRating": 7.0, "numVotes": 3000},
    {"tconst": "tt0000103", "averageRating": 7.2, "numVotes": 5000},
    {"tconst": "tt0000104", "averageRating": 6.6, "numVotes": 7000},
    {"tconst": "tt0000199", "averageRating": 8.0, "numVotes": 9000},
]
# Population mean and standard deviation of the four titles' votes.
VOTES_MEAN = 4000.0
VOTES_STD = 2236.0679774997896

# nm0000007, nm0000008, nm0000009 and tt0000199 are unknown, so those credits
# add no edge.
PRINCIPALS = [
    {
        "tconst": "tt0000101",
        "ordering": 10,
        "nconst": "nm0000009",
        "category": "actor",
        "job": "\\N",
        "characters": '["Extra"]',
    },
    {
        "tconst": "tt0000101",
        "ordering": 5,
        "nconst": "nm0000004",
        "category": "director",
        "job": "\\N",
        "characters": "\\N",
    },
    {
        "tconst": "tt0000101",
        "ordering": 1,
        "nconst": "nm0000001",
        "category": "actor",
        "job": "\\N",
        "characters": '["Lead"]',
    },
    {
        "tconst": "tt0000102",
        "ordering": 1,
        "nconst": "nm0000008",
        "category": "actress",
        "job": "\\N",
        "characters": '["Lead"]',
    },
    {
        "tconst": "tt0000102",
        "ordering": 2,
        "nconst": "nm0000001",
        "category": "actor",
        "job": "\\N",
        "characters": '["Friend"]',
    },
    {
        "tconst": "tt0000199",
        "ordering": 9,
        "nconst": "nm0000007",
        "category": "writer",
        "job": "screenplay",
        "characters": "\\N",
    },
    {
        "tconst": "tt0000104",
        "ordering": 3,
        "nconst": "nm0000002",
        "category": "actress",
        "job": "\\N",
        "characters": '["Neighbour"]',
    },
]


def make_graph():
    g = nx.Graph()
    for row in NAMES:
        imdb_tsv.add_person(g, row)
    for row in BASICS:
        imdb_tsv.add_work(g, row)
    for row in RATINGS:
        imdb_tsv.update_rating(g, row)
    for row in PRINCIPALS:
        imdb_tsv.add_contribution(g, row)
    return g
