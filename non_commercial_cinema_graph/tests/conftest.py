import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .. import (
    imdb_non_commercial_orm_models as imdb_orm,
)


@pytest.fixture
def engine():
    """Fixture to create a SQLAlchemy engine."""
    return create_engine("sqlite:///:memory:")


@pytest.fixture(scope="function")
def session(engine):
    imdb_orm.Base.metadata.create_all(bind=engine)

    with sessionmaker(bind=engine)() as session:
        yield session

    imdb_orm.Base.metadata.drop_all(bind=engine)


@pytest.fixture
def name_basics_data():
    return [
        {
            "nconst": 1001,
            "knownForTitles": "0000001,0000002",
            "primaryName": "John Doe",
            "primaryProfession": "actor,producer",
            "deathYear": 1990,
            "birthYear": 1940,
        },
        {
            "nconst": 1002,
            "knownForTitles": "0000003,0000004",
            "primaryName": "Jane Smith",
            "primaryProfession": "director",
            "deathYear": None,
            "birthYear": 1980,
        },
        {
            "nconst": 1003,
            "knownForTitles": "0000005",
            "primaryName": "Alice Johnson",
            "primaryProfession": "writer",
            "deathYear": None,
            "birthYear": 1975,
        },
        {
            "nconst": 1004,
            "knownForTitles": "0000006",
            "primaryName": "Bob Brown",
            "primaryProfession": "actor",
            "deathYear": None,
            "birthYear": 1965,
        },
        {
            "nconst": 1005,
            "knownForTitles": "0000007,0000008",
            "primaryName": "Charlie Davis",
            "primaryProfession": "producer",
            "deathYear": 2020,
            "birthYear": 1950,
        },
    ]


@pytest.fixture
def title_akas_data():
    return [
        {
            "titleId": 2001,
            "ordering": 1,
            "attributes": None,
            "types": "alternative",
            "title": "Alt Title One",
            "isOriginalTitle": True,
            "language": "en",
            "region": "US",
        },
        {
            "titleId": 2002,
            "ordering": 1,
            "attributes": None,
            "types": "dvd",
            "title": "Alt Title Two",
            "isOriginalTitle": False,
            "language": "fr",
            "region": "FR",
        },
        {
            "titleId": 2003,
            "ordering": 1,
            "attributes": "festival",
            "types": "festival",
            "title": "Alt Title Three",
            "isOriginalTitle": True,
            "language": "en",
            "region": "UK",
        },
        {
            "titleId": 2004,
            "ordering": 1,
            "attributes": "imdbDisplay",
            "types": "tv",
            "title": "Alt Title Four",
            "isOriginalTitle": False,
            "language": "es",
            "region": "ES",
        },
        {
            "titleId": 2005,
            "ordering": 1,
            "attributes": None,
            "types": "video",
            "title": "Alt Title Five",
            "isOriginalTitle": True,
            "language": "en",
            "region": "US",
        },
    ]


@pytest.fixture
def title_basics_data():
    return [
        {
            "tconst": 3001,
            "primaryTitle": "Movie One",
            "originalTitle": "Original Movie One",
            "titleType": "movie",
            "isAdult": False,
            "startYear": 1999,
            "endYear": None,
            "runtimeMinutes": 120,
            "genres": "Drama",
        },
        {
            "tconst": 3002,
            "primaryTitle": "Movie Two",
            "originalTitle": "Original Movie Two",
            "titleType": "movie",
            "isAdult": True,
            "startYear": 2005,
            "endYear": None,
            "runtimeMinutes": 95,
            "genres": "Action",
        },
        {
            "tconst": 3003,
            "primaryTitle": "TV Show One",
            "originalTitle": "Original TV Show One",
            "titleType": "tv series",
            "isAdult": False,
            "startYear": 2010,
            "endYear": 2015,
            "runtimeMinutes": 45,
            "genres": "Comedy",
        },
        {
            "tconst": 3004,
            "primaryTitle": "TV Show Two",
            "originalTitle": "Original TV Show Two",
            "titleType": "tv series",
            "isAdult": False,
            "startYear": 2018,
            "endYear": None,
            "runtimeMinutes": 30,
            "genres": "Documentary",
        },
        {
            "tconst": 3005,
            "primaryTitle": "Documentary One",
            "originalTitle": "Original Documentary One",
            "titleType": "documentary",
            "isAdult": False,
            "startYear": 2021,
            "endYear": None,
            "runtimeMinutes": 90,
            "genres": "Documentary",
        },
    ]


@pytest.fixture
def title_crew_data():
    return [
        {"tconst": 4001, "writers": "1001,1002", "directors": "1003"},
        {"tconst": 4002, "writers": "1004", "directors": "1005"},
        {"tconst": 4003, "writers": "1006,1007", "directors": "1008,1009"},
        {"tconst": 4004, "writers": "1010", "directors": "1011"},
        {"tconst": 4005, "writers": "1012", "directors": "1013,1014"},
    ]


@pytest.fixture
def title_episode_data():
    return [
        {"tconst": 5001, "parentTconst": 3003, "seasonNumber": 1, "episodeNumber": 1},
        {"tconst": 5002, "parentTconst": 3003, "seasonNumber": 1, "episodeNumber": 2},
        {"tconst": 5003, "parentTconst": 3004, "seasonNumber": 1, "episodeNumber": 1},
        {"tconst": 5004, "parentTconst": 3004, "seasonNumber": 1, "episodeNumber": 2},
        {"tconst": 5005, "parentTconst": 3004, "seasonNumber": 2, "episodeNumber": 1},
    ]


@pytest.fixture
def title_principals_data():
    return [
        {
            "tconst": 6001,
            "nconst": 1001,
            "ordering": 1,
            "job": "actor",
            "category": "actor",
            "characters": "Character One",
        },
        {
            "tconst": 6002,
            "nconst": 1002,
            "ordering": 1,
            "job": "director",
            "category": "director",
            "characters": None,
        },
        {
            "tconst": 6003,
            "nconst": 1003,
            "ordering": 1,
            "job": "producer",
            "category": "producer",
            "characters": None,
        },
        {
            "tconst": 6004,
            "nconst": 1004,
            "ordering": 1,
            "job": "writer",
            "category": "writer",
            "characters": None,
        },
        {
            "tconst": 6005,
            "nconst": 1005,
            "ordering": 1,
            "job": "cinematographer",
            "category": "cinematographer",
            "characters": None,
        },
    ]


@pytest.fixture
def title_ratings_data():
    return [
        {"tconst": 7001, "averageRating": 8.5, "numVotes": 1500},
        {"tconst": 7002, "averageRating": 7.2, "numVotes": 3000},
        {"tconst": 7003, "averageRating": 6.9, "numVotes": 2000},
        {"tconst": 7004, "averageRating": 9.1, "numVotes": 5000},
        {"tconst": 7005, "averageRating": 5.4, "numVotes": 800},
    ]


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
