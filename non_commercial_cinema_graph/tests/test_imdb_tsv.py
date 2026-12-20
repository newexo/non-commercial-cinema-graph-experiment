import gzip
import math

import networkx as nx
import pandas as pd
from art_graph.cinegraph.node_types import PersonNode, WorkNode

from .. import imdb_tsv
from .tsv_rows import BASICS, NAMES, PRINCIPALS, RATINGS, make_graph

ADA, BEA, CY, DEE = (PersonNode(i) for i in (1, 2, 3, 4))
FIRST, SECOND, FOURTH = WorkNode(101), WorkNode(102), WorkNode(104)


def test_person_node():
    ada = imdb_tsv.IMDbPersonNode("nm0000001")
    assert ada.id == 1
    assert ada.is_person
    assert ada == ADA


def test_work_node():
    first = imdb_tsv.IMDbWorkNode("tt0000101")
    assert first.id == 101
    assert not first.is_person
    assert first == FIRST


def test_add_person():
    g = nx.Graph()
    imdb_tsv.add_person(g, NAMES[0])
    assert g.nodes[ADA] == {
        "name": "Ada Lark",
        "birth": "1900",
        "death": "1980",
        "professions": {"soundtrack", "actor"},
        "known": {FIRST, SECOND},
    }


def test_add_person_with_no_known_titles():
    g = nx.Graph()
    imdb_tsv.add_person(g, NAMES[2])
    assert g.nodes[CY]["known"] == set()


def test_add_person_with_no_professions():
    # pandas reads an empty field as NaN, a float.
    g = nx.Graph()
    imdb_tsv.add_person(g, {**NAMES[0], "primaryProfession": math.nan})
    assert g.nodes[ADA]["professions"] == set()


def test_add_work():
    g = nx.Graph()
    imdb_tsv.add_work(g, BASICS[0])
    assert g.nodes[FIRST] == {
        "title": "First Film",
        "adult": 0,
        "start": "1950",
        "end": "\\N",
        "runtime": "100",
        "genres": {"Comedy", "Musical"},
    }


def test_add_work_with_no_genres():
    g = nx.Graph()
    imdb_tsv.add_work(g, {**BASICS[0], "genres": math.nan})
    assert g.nodes[FIRST]["genres"] == set()


def test_update_rating():
    g = nx.Graph()
    imdb_tsv.add_work(g, BASICS[0])
    imdb_tsv.update_rating(g, RATINGS[0])
    assert g.nodes[FIRST]["rating"] == 6.9
    assert g.nodes[FIRST]["votes"] == 1000


def test_update_rating_ignores_unknown_title():
    g = nx.Graph()
    imdb_tsv.update_rating(g, RATINGS[4])
    assert len(g) == 0


def test_add_contribution():
    g = make_graph()
    assert g.edges[(ADA, FIRST)] == {
        "ordering": 1,
        "contributions": {"actor": {"job": "\\N"}},
    }


def test_add_contribution_skips_unknown_people_and_titles():
    g = make_graph()
    expected = [(ADA, FIRST), (ADA, SECOND), (BEA, FOURTH), (DEE, FIRST)]
    assert {frozenset(e) for e in g.edges} == {frozenset(e) for e in expected}


def test_add_contribution_merges_a_second_role():
    g = make_graph()
    imdb_tsv.add_contribution(
        g,
        {
            "tconst": "tt0000101",
            "ordering": 4,
            "nconst": "nm0000004",
            "category": "writer",
            "job": "story",
        },
    )
    assert g.edges[(DEE, FIRST)] == {
        "ordering": 4,
        "contributions": {"director": {"job": "\\N"}, "writer": {"job": "story"}},
    }


def test_add_contribution_keeps_the_best_billing():
    g = make_graph()
    imdb_tsv.add_contribution(
        g,
        {
            "tconst": "tt0000101",
            "ordering": 9,
            "nconst": "nm0000001",
            "category": "producer",
            "job": "\\N",
        },
    )
    assert g.edges[(ADA, FIRST)]["ordering"] == 1


def test_has_profession():
    g = make_graph()
    assert not imdb_tsv.has_profession_in_graph(g, PersonNode(8888888888), "actor")
    assert not imdb_tsv.has_profession_in_graph(g, ADA, "producer")
    assert imdb_tsv.has_profession_in_graph(g, CY, "producer")


def test_is_actor_and_actress():
    g = make_graph()
    assert imdb_tsv.is_actor_in_graph(g, ADA)
    assert not imdb_tsv.is_actor_in_graph(g, BEA)
    assert not imdb_tsv.is_actress_in_graph(g, ADA)
    assert imdb_tsv.is_actress_in_graph(g, BEA)
    assert imdb_tsv.did_acting_in_graph(g, ADA)
    assert imdb_tsv.did_acting_in_graph(g, CY)


def test_contributed_as():
    g = make_graph()
    assert imdb_tsv.contributed_as_in_graph(g, DEE, FIRST, "director")
    assert not imdb_tsv.contributed_as_in_graph(g, DEE, FIRST, "cook")
    assert not imdb_tsv.contributed_as_in_graph(g, DEE, FOURTH, "director")


def test_acted_in():
    g = make_graph()
    assert not imdb_tsv.acted_in_in_graph(g, DEE, FIRST)
    assert imdb_tsv.acted_in_in_graph(g, ADA, FIRST)
    assert not imdb_tsv.acted_in_in_graph(g, ADA, FOURTH)
    assert imdb_tsv.acted_in_in_graph(g, BEA, FOURTH)


def test_votes_and_rating():
    g = make_graph()
    assert imdb_tsv.get_votes(g.nodes[FIRST]) == 1000
    assert imdb_tsv.get_rating(g.nodes[FOURTH]) == 6.6
    assert imdb_tsv.get_votes({}) == 0
    assert imdb_tsv.get_rating({}) == 0


def test_order():
    g = make_graph()
    assert imdb_tsv.get_order(g.edges[(ADA, FIRST)]) == 1
    assert imdb_tsv.get_order(g.edges[(ADA, SECOND)]) == 2
    assert imdb_tsv.get_order(g.edges[(BEA, FOURTH)]) == 3
    assert imdb_tsv.get_order(g.edges[(DEE, FIRST)]) == 5
    assert imdb_tsv.get_order({}) == 10
    assert imdb_tsv.get_order({"ordering": 40}) == 10


def _write_tsv_gz(path, rows):
    header = list(rows[0])
    lines = ["\t".join(header)] + ["\t".join(str(r[h]) for h in header) for r in rows]
    with gzip.open(path, "wt") as f:
        f.write("\n".join(lines) + "\n")


def test_loaders_read_from_the_data_directory(tmp_path):
    _write_tsv_gz(tmp_path / "name.basics.tsv.gz", NAMES)
    _write_tsv_gz(tmp_path / "title.basics.tsv.gz", BASICS)
    _write_tsv_gz(tmp_path / "title.ratings.tsv.gz", RATINGS)
    _write_tsv_gz(tmp_path / "title.principals.tsv.gz", PRINCIPALS)
    names = imdb_tsv.load_names(tmp_path)
    basics = imdb_tsv.load_basics(tmp_path)
    ratings = imdb_tsv.load_ratings(tmp_path)
    principals = imdb_tsv.load_principals(tmp_path)
    assert isinstance(names, pd.DataFrame)
    assert list(names["primaryName"]) == [r["primaryName"] for r in NAMES]
    assert list(basics["tconst"]) == [r["tconst"] for r in BASICS]
    assert list(ratings["numVotes"]) == [r["numVotes"] for r in RATINGS]
    assert list(principals["category"]) == [r["category"] for r in PRINCIPALS]


def test_graph_from_loaded_rows(tmp_path):
    _write_tsv_gz(tmp_path / "name.basics.tsv.gz", NAMES)
    g = nx.Graph()
    for _, row in imdb_tsv.load_names(tmp_path).iterrows():
        imdb_tsv.add_person(g, row)
    assert g.nodes[ADA]["known"] == {FIRST, SECOND}
    assert g.nodes[CY]["known"] == set()
