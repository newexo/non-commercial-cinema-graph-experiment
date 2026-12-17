import pytest
from art_graph.cinegraph.node_types import PersonNode, WorkNode

from .. import name_lookup, queries


def edges(query):
    g = queries.compute_graph(query)
    return {
        (e[0].id, e[1].id) if e[0].is_person else (e[1].id, e[0].id) for e in g.edges
    }


def test_compute_graph_links_people_to_works(db):
    g = queries.compute_graph(queries.full_graph_query(db))
    assert PersonNode(10) in g and WorkNode(1) in g
    assert g.has_edge(PersonNode(10), WorkNode(1))


def test_full_graph_has_actors_in_films_only(db):
    assert edges(queries.full_graph_query(db)) == {
        (10, 1),
        (11, 1),
        (12, 1),
        (11, 2),
        (12, 3),
    }


def test_curated_graph_keeps_named_people_and_titles(db):
    query = queries.curated_graph_query(
        db, ["Ada Example", "Ben Example"], ["One", "Two"]
    )
    assert edges(query) == {(10, 1), (11, 1), (11, 2)}


def test_famous_graph_keeps_first_two_billed_in_well_rated_popular_films(db):
    assert edges(queries.famous_query(db)) == {(10, 1), (11, 1)}


def test_name_and_title_lookup(db):
    assert name_lookup.name_lookup(db, 11) == "Ben Example"
    assert name_lookup.title_lookup(db, 2) == "Two"
    assert name_lookup.node_lookup(db, PersonNode(12)) == "Cy Example"
    assert name_lookup.node_lookup(db, WorkNode(3)) == "Three"


def test_lookup_of_unknown_ids(db):
    with pytest.raises(name_lookup.NameNotFound):
        name_lookup.name_lookup(db, 99)
    with pytest.raises(name_lookup.TitleNotFound):
        name_lookup.title_lookup(db, 99)


def test_famous_query_joins_titles_before_referring_to_them(db):
    sql = str(queries.famous_query(db))
    from_clause = sql.split("FROM", 1)[1].split("WHERE", 1)[0]
    assert from_clause.index("JOIN title_basics") < from_clause.index(
        "title_ratings ON"
    )
