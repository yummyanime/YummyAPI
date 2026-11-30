from typing import Optional, Sequence, Union

from ._abs import IApiMethods, fields
from ..structs.blogger import CategoryType, IBloggerVideoAnimeJson
from ..structs.likes import ILikesJson


class BloggerVideos(IApiMethods):
    def __init__(self, api, path: str):
        super().__init__(api)
        self._path = path

    async def list(
            self, *, category: Optional[Union[CategoryType, str]] = None, offset: Optional[int] = None,
            limit: Optional[int] = None, sort: Optional[str] = None, blogger_id: Optional[int] = None,
    ):
        return await self.method(
            self._path, 'GET', fields(category=category, offset=offset, limit=limit, sort=sort, blogger_id=blogger_id),
            type=list[IBloggerVideoAnimeJson],
        )

    async def get(self, video_id: int):
        return await self.method(f'{self._path}/{video_id}', 'GET', type=IBloggerVideoAnimeJson)

    async def create(
            self, title: str, category: Union[CategoryType, str], iframe: str, *,
            has_spoiler: bool, descriptions: dict, previews: dict, anime_ids: Sequence[dict],
            language: Optional[str] = None,
    ):
        """Create a video with small/full descriptions and small/big previews."""
        body = fields(
            title=title, category=category.value if isinstance(category, CategoryType) else category,
            iframe=iframe, has_spoiler=has_spoiler, descriptions=descriptions, previews=previews,
            anime_ids=anime_ids, language=language,
        )
        return await self.method(self._path, 'POST', body)

    async def update(
            self, video_id: int, title: str, category: Union[CategoryType, str], iframe: str, *,
            has_spoiler: bool, descriptions: dict, previews: dict, anime_ids: Sequence[dict],
    ):
        body = {
            'title': title, 'category': category.value if isinstance(category, CategoryType) else category,
            'iframe': iframe, 'has_spoiler': has_spoiler, 'descriptions': descriptions,
            'previews': previews, 'anime_ids': anime_ids,
        }
        return await self.method(f'{self._path}/{video_id}', 'PUT', body, type=bool)

    async def delete(self, video_id: int):
        return await self.method(f'{self._path}/{video_id}', 'DELETE', type=bool)

    async def vote(self, video_id: int, action: str):
        return await self.method(f'{self._path}/{video_id}/vote', 'PUT', {'action': action}, type=ILikesJson)

    async def remove_vote(self, video_id: int):
        return await self.method(f'{self._path}/{video_id}/vote', 'DELETE', type=ILikesJson)


class Bloggers(IApiMethods):
    def __init__(self, api):
        super().__init__(api)
        self.videos = BloggerVideos(api, '/bloggers/videos')
        self.video = BloggerVideos(api, '/bloggers/video')  # Deprecated route prefix.

    async def list(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method('/bloggers', 'GET', fields(offset=offset, limit=limit))

    async def get(self, blogger_id: int):
        return await self.method(f'/bloggers/{blogger_id}', 'GET')

    async def subscribe(self, blogger_id: int):
        return await self.method(f'/bloggers/{blogger_id}/subscribe', 'PUT')

    async def unsubscribe(self, blogger_id: int):
        return await self.method(f'/bloggers/{blogger_id}/subscribe', 'DELETE')
