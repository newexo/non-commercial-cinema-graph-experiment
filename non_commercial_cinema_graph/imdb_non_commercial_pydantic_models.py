from pydantic import BaseModel, ConfigDict, field_validator

from . import imdb_ids
from . import imdb_non_commercial_orm_models as imdb_orm


class NonCommercialIMDbBaseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class NameBasics(NonCommercialIMDbBaseModel):
    nconst: int
    knownForTitles: str | None = None
    primaryName: str | None = None
    primaryProfession: str | None = None
    deathYear: int | None = None
    birthYear: int | None = None

    @field_validator("nconst", mode="before")
    def check_nconst(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    @field_validator("knownForTitles", mode="before")
    def check_knownForTitles(cls, v):
        if not v:
            return None
        return imdb_ids.strip_id_prefixes(v)

    def to_orm(self) -> imdb_orm.NameBasics:
        return imdb_orm.NameBasics(**dict(self))


class TitleAkas(NonCommercialIMDbBaseModel):
    titleId: int
    ordering: int | None = None
    attributes: str | None = None
    types: str | None = None
    title: str | None = None
    isOriginalTitle: bool | None = None
    language: str | None = None
    region: str | None = None

    @field_validator("titleId", mode="before")
    def check_titleId(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    def to_orm(self) -> imdb_orm.TitleAkas:
        return imdb_orm.TitleAkas(**dict(self))


class TitleBasics(NonCommercialIMDbBaseModel):
    tconst: int
    primaryTitle: str | None = None
    originalTitle: str | None = None
    titleType: str | None = None
    isAdult: bool | None = None
    startYear: int | None = None
    endYear: int | None = None
    runtimeMinutes: int | None = None
    genres: str | None = None

    @field_validator("titleType", mode="before")
    def check_titleType(cls, v):
        return imdb_ids.title_kind(v)

    @field_validator("tconst", mode="before")
    def check_tconst(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    def to_orm(self) -> imdb_orm.TitleBasics:
        return imdb_orm.TitleBasics(**dict(self))


class TitleCrew(NonCommercialIMDbBaseModel):
    tconst: int
    writers: str | None = None
    directors: str | None = None

    @field_validator("tconst", mode="before")
    def check_tconst(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    @field_validator("writers", mode="before")
    def check_writers(cls, v):
        return imdb_ids.strip_id_prefixes(v)

    @field_validator("directors", mode="before")
    def check_directors(cls, v):
        return imdb_ids.strip_id_prefixes(v)

    def to_orm(self) -> imdb_orm.TitleCrew:
        return imdb_orm.TitleCrew(**dict(self))


class TitleEpisode(NonCommercialIMDbBaseModel):
    tconst: int
    parentTconst: int | None = None
    seasonNumber: int | None = None
    episodeNumber: int | None = None

    @field_validator("tconst", mode="before")
    def check_tconst(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    @field_validator("parentTconst", mode="before")
    def check_parentTconst(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    def to_orm(self) -> imdb_orm.TitleEpisode:
        return imdb_orm.TitleEpisode(**dict(self))


class TitlePrincipals(NonCommercialIMDbBaseModel):
    tconst: int
    nconst: int
    ordering: int | None = None
    job: str | None = None
    category: str | None = None
    characters: str | None = None

    @field_validator("tconst", mode="before")
    def check_tconst(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    @field_validator("nconst", mode="before")
    def check_nconst(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    def to_orm(self) -> imdb_orm.TitlePrincipals:
        return imdb_orm.TitlePrincipals(**dict(self))


class TitleRatings(NonCommercialIMDbBaseModel):
    tconst: int
    averageRating: float | None = None
    numVotes: int | None = None

    @field_validator("tconst", mode="before")
    def check_tconst(cls, v):
        try:
            return int(v)
        except ValueError:
            return imdb_ids.id_to_int(v)

    def to_orm(self) -> imdb_orm.TitleRatings:
        return imdb_orm.TitleRatings(**dict(self))


NAME2PYD = {
    imdb_orm.NameBasics.__tablename__: NameBasics,
    imdb_orm.TitleAkas.__tablename__: TitleAkas,
    imdb_orm.TitleBasics.__tablename__: TitleBasics,
    imdb_orm.TitleCrew.__tablename__: TitleCrew,
    imdb_orm.TitleEpisode.__tablename__: TitleEpisode,
    imdb_orm.TitlePrincipals.__tablename__: TitlePrincipals,
    imdb_orm.TitleRatings.__tablename__: TitleRatings,
}
