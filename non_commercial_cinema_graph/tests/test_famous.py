import networkx as nx
import pytest
from art_graph.cinegraph import graph_io
from art_graph.cinegraph.node_types import PersonNode, WorkNode

from .. import famous
from .. import imdb_non_commercial_orm_models as imdb_orm


@pytest.fixture
def famous_db(db):
    """The shared database, plus two more famous films.

    Film 6 brings Ada a second famous film, with Di. Film 7's two people are in
    no other famous film, so they form a second connected piece.
    """
    db.add_all(
        [
            imdb_orm.TitleBasics(
                tconst=6, titleType="movie", isAdult=False, originalTitle="Six"
            ),
            imdb_orm.TitleBasics(
                tconst=7, titleType="movie", isAdult=False, originalTitle="Seven"
            ),
            imdb_orm.TitleRatings(tconst=6, averageRating=7.0, numVotes=20000),
            imdb_orm.TitleRatings(tconst=7, averageRating=6.5, numVotes=15000),
            imdb_orm.NameBasics(nconst=14, primaryName="Ed Example"),
            imdb_orm.NameBasics(nconst=15, primaryName="Flo Example"),
        ]
    )
    db.add_all(
        imdb_orm.TitlePrincipals(tconst=t, ordering=o, nconst=n, category=c)
        for t, o, n, c in [
            (6, 1, 10, "actress"),
            (6, 2, 13, "actress"),
            (7, 1, 14, "actor"),
            (7, 2, 15, "actress"),
        ]
    )
    db.commit()
    return db


def test_famous_graph(famous_db):
    g = famous.famous_graph(famous_db)
    assert {frozenset(e) for e in g.edges} == {
        frozenset(e)
        for e in [
            (PersonNode(10), WorkNode(1)),
            (PersonNode(11), WorkNode(1)),
            (PersonNode(10), WorkNode(6)),
            (PersonNode(13), WorkNode(6)),
            (PersonNode(14), WorkNode(7)),
            (PersonNode(15), WorkNode(7)),
        ]
    }


def test_summarize(famous_db):
    g = famous.famous_graph(famous_db)
    assert famous.summarize(g, famous_db, top=2) == {
        "people": 5,
        "films": 3,
        "edges": 6,
        "components": 2,
        "largest_component": 5,
        "top_people": [("Ada Example", 10, 2), ("Ben Example", 11, 1)],
    }


def test_summarize_breaks_ties_by_name(famous_db):
    g = famous.famous_graph(famous_db)
    names = [name for name, _, _ in famous.summarize(g, famous_db, top=5)["top_people"]]
    assert names == [
        "Ada Example",
        "Ben Example",
        "Di Example",
        "Ed Example",
        "Flo Example",
    ]


def test_summarize_an_empty_graph(session):
    assert famous.summarize(nx.Graph(), session) == {
        "people": 0,
        "films": 0,
        "edges": 0,
        "components": 0,
        "largest_component": 0,
        "top_people": [],
    }


def test_format_summary(famous_db):
    g = famous.famous_graph(famous_db)
    text = famous.format_summary(famous.summarize(g, famous_db, top=1))
    assert text == (
        "5 people, 3 films, 6 edges\n"
        "2 connected pieces; the largest has 5 of 8 nodes (62.5%)\n"
        "people with the most films:\n"
        "     2  Ada Example (nm0000010)"
    )


def test_save_famous_graph(famous_db, tmp_path):
    g = famous.famous_graph(famous_db)
    path = tmp_path / "famous.jsonl"
    graph_io.save(g, path)
    assert nx.utils.graphs_equal(g, graph_io.load(path))
