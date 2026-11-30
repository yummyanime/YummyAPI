from __future__ import annotations

from typing import Any, Optional, Sequence, Union

from ._abs import IApiMethods, fields, segment
from ..structs import (
    AnimeCatalogResponse,
    AnimeFeedResponse,
    AnimeGenresResponse,
    AnimeRateResponse,
    AnimeReviewsResponse,
    AnimeSchedule,
    AnimeTypesCountsResponse,
    IAnimeRateResponse,
    IAnimeVideo,
    IBloggerVideoAnimeJson,
    IGenreJsonFull,
    IOneAnimeJson,
    ITrailerJson,
    ReviewsSortType,
    UserListResponse,
    YummyAnswer,
)
from ..structs.likes import ILikesJson


class AnimeList(IApiMethods):
    async def set_it(self, anime_id: int, list: int, date: Optional[int] = None):
        return await self.method(f'/anime/{anime_id}/list', 'PUT', fields(list=list, date=date))

    async def set_favorite(self, anime_id: int, date: Optional[int] = None):
        return await self.method(f'/anime/{anime_id}/list/fav', 'PUT', fields(date=date), type=bool)

    async def remove_favorite(self, anime_id: int):
        return await self.method(f'/anime/{anime_id}/list/fav', 'DELETE', type=bool)

    async def remove_it(self, anime_id: int):
        return await self.method(f'/anime/{anime_id}/list', 'DELETE', type=bool)

    async def get(self, anime_id: int):
        return await self.method(f'/anime/{anime_id}/list', 'GET')

    async def get_users_lists(self, anime_id: int):
        return await self.method(f'/anime/{anime_id}/lists', 'GET', type=list[UserListResponse])


class AnimeRate(IApiMethods):
    async def set_rate(self, anime_id: int, rate: int):
        return await self.method(f'/anime/{anime_id}/rate', 'PUT', {'rate': rate}, type=AnimeRateResponse)

    async def remove_rate(self, anime_id: int):
        return await self.method(f'/anime/{anime_id}/rate', 'DELETE', type=AnimeRateResponse)

    async def get_anime_rates(self, anime_id: int, *, singular: bool = False):
        """Get the ratings distribution. Use the singular path with ``singular=True``."""
        suffix = 'rate' if singular else 'rates'
        return await self.method(f'/anime/{anime_id}/{suffix}', 'GET', type=list[IAnimeRateResponse])


class Trailers(IApiMethods):
    async def get_by_anime(self, anime_id: int):
        return await self.method(f'/anime/{anime_id}/trailers', 'GET', type=list[ITrailerJson])


class Genres(IApiMethods):
    async def get_by_id(self, genre_id: Union[int, str]) -> YummyAnswer[IGenreJsonFull]:
        """Get a genre by numeric ID or alias."""
        return await self.method(f'/anime/genres/{segment(genre_id)}', 'GET', type=IGenreJsonFull)

    async def get_all(self):
        return await self.method('/anime/genres', 'GET', type=AnimeGenresResponse)


class Anime(IApiMethods):
    def __init__(self, api):
        super().__init__(api)
        self.list = AnimeList(api)
        self.rate = AnimeRate(api)
        self.trailers = Trailers(api)
        self.genres = Genres(api)

    async def get_schedule(self):
        return await self.method('/anime/schedule', 'GET', type=list[AnimeSchedule])

    async def get_type_counts(self) -> YummyAnswer[list[AnimeTypesCountsResponse]]:
        return await self.method('/anime/counts/types', 'GET', type=list[AnimeTypesCountsResponse])

    async def get_catalog(self) -> YummyAnswer[AnimeCatalogResponse]:
        return await self.method('/anime/catalog', 'GET', type=AnimeCatalogResponse)

    async def get(self, id: Union[str, int], need_videos: bool = False) -> YummyAnswer[Optional[IOneAnimeJson]]:
        return await self.method(
            f'/anime/{segment(id)}', 'GET', {'need_videos': True} if need_videos else {},
            type=IOneAnimeJson,
        )

    async def get_videos(self, anime_id: int) -> YummyAnswer[list[IAnimeVideo]]:
        return await self.method(f'/anime/{anime_id}/videos', 'GET', type=list[IAnimeVideo])

    async def get_studio(self, url: str):
        return await self.method(f'/anime/studio/{segment(url)}', 'GET')

    async def get_director(self, director_id: int):
        return await self.method(f'/director/{director_id}', 'GET')

    async def search(self, query: str, limit: int = 5, offset: int = 0) -> YummyAnswer[list[IOneAnimeJson]]:
        return await self.method('/search', 'GET', {'q': query, 'limit': limit, 'offset': offset},
                                 type=list[IOneAnimeJson])

    async def feed(self, watches: Optional[Sequence[str]] = None):
        """Get the homepage feed, optionally merging local video watch entries."""
        return await self.method('/feed', 'GET', fields(watches=watches), type=AnimeFeedResponse)

    async def get_recommendations(
            self, anime_id: int, *, from_ai: Optional[bool] = None, limit: Optional[int] = None,
            offset: Optional[int] = None,
    ) -> YummyAnswer[list[IOneAnimeJson]]:
        return await self.method(
            f'/anime/{anime_id}/recommendations', 'GET', fields(from_ai=from_ai, limit=limit, offset=offset),
            type=list[IOneAnimeJson],
        )

    async def get_collections(self, anime_id: int, *, limit: Optional[int] = None, offset: Optional[int] = None):
        return await self.method(f'/anime/{anime_id}/collections', 'GET', fields(limit=limit, offset=offset))

    async def do_not_recommend(self, anime_id: int):
        return await self.method(f'/anime/{anime_id}/recommend', 'DELETE', type=bool)

    async def recommend(self, anime_id: int):
        return await self.method(f'/anime/{anime_id}/recommend', 'PUT', type=bool)

    async def vote_recommendation(self, anime_id: int, similar_id: int, action: int):
        return await self.method(
            f'/anime/{anime_id}/recommend/{similar_id}/vote', 'PUT', {'action': action}, type=ILikesJson,
        )

    async def remove_recommendation_vote(self, anime_id: int, similar_id: int):
        return await self.method(f'/anime/{anime_id}/recommend/{similar_id}/vote', 'DELETE', type=ILikesJson)

    async def filter(self, filters: Optional[dict] = None, **query: Any):
        """Filter anime with the server's query fields, such as ``genres`` and ``from_year``."""
        return await self.method('/anime', 'GET', {**(filters or {}), **query}, type=list[IOneAnimeJson])

    async def get_blogger_videos(
            self, anime_id: int, limit: int = 5, offset: int = 0,
    ) -> YummyAnswer[list[IBloggerVideoAnimeJson]]:
        return await self.method(
            f'/anime/{anime_id}/bloggervideos', 'GET', {'limit': limit, 'offset': offset},
            type=list[IBloggerVideoAnimeJson],
        )

    async def get_anime_reviews(
            self, anime_id: int, limit: int = 5, offset: int = 0, sort: Union[ReviewsSortType, str] = 'new',
    ) -> YummyAnswer[AnimeReviewsResponse]:
        return await self.method(
            f'/anime/{anime_id}/reviews', 'GET', {'limit': limit, 'offset': offset, 'sort': sort},
            type=AnimeReviewsResponse,
        )
