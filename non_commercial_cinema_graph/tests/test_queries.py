import pytest
from art_graph.cinegraph.node_types import PersonNode, WorkNode

from .. import imdb_non_commercial_orm_models as imdb_orm
from .. import name_lookup, queries


@pytest.fixture
def db(session):
    """Three films, one series and one adult film, with their casts.

    Film 1 is well rated with many votes; film 2 is well rated with few votes;
    film 3 is poorly rated with many votes.
    """
    session.add_all(
        [
            imdb_orm.TitleBasics(
                tconst=1, titleType="movie", isAdult=False, originalTitle="One"
            ),
            imdb_orm.TitleBasics(
                tconst=2, titleType="movie", isAdult=False, originalTitle="Two"
            ),
            imdb_orm.TitleBasics(
                tconst=3, titleType="movie", isAdult=False, originalTitle="Three"
            ),
            imdb_orm.TitleBasics(
                tconst=4, titleType="tv series", isAdult=False, originalTitle="Four"
            ),
            imdb_orm.TitleBasics(
                tconst=5, titleType="movie", isAdult=True, originalTitle="Five"
            ),
            imdb_orm.TitleRatings(tconst=1, averageRating=7.5, numVotes=50000),
            imdb_orm.TitleRatings(tconst=2, averageRating=8.0, numVotes=500),
            imdb_orm.TitleRatings(tconst=3, averageRating=4.0, numVotes=90000),
            imdb_orm.NameBasics(nconst=10, primaryName="Ada Example"),
            imdb_orm.NameBasics(nconst=11, primaryName="Ben Example"),
            imdb_orm.NameBasics(nconst=12, primaryName="Cy Example"),
            imdb_orm.NameBasics(nconst=13, primaryName="Di Example"),
        ]
    )
    principals = [
        (1, 1, 10, "actress"),
        (1, 2, 11, "actor"),
        (1, 3, 12, "actor"),
        (1, 4, 13, "director"),
        (2, 1, 11, "actor"),
        (3, 1, 12, "actor"),
        (4, 1, 10, "actress"),
        (5, 1, 13, "actress"),
    ]
    session.add_all(
        imdb_orm.TitlePrincipals(tconst=t, ordering=o, nconst=n, category=c)
        for t, o, n, c in principals
    )
    session.commit()
    return session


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
