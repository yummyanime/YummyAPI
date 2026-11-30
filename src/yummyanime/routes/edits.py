from typing import Optional, Sequence

from ._abs import IApiMethods, fields


class EditRequests(IApiMethods):
    async def list(
            self, *, offset: Optional[int] = None, limit: Optional[int] = None, sort: Optional[str] = None,
            status: Optional[str] = None, owner_id: Optional[int] = None, anime_id: Optional[int] = None,
    ):
        query = fields(offset=offset, limit=limit, sort=sort, status=status, owner_id=owner_id, anime_id=anime_id)
        return await self.method(self._path, 'GET', query)

    async def get(self, edit_id: int):
        return await self.method(f'{self._path}/{edit_id}', 'GET')

    async def get_voters(self, edit_id: int):
        return await self.method(f'{self._path}/{edit_id}/vote', 'GET')

    async def vote(self, edit_id: int, like: bool):
        return await self.method(f'{self._path}/{edit_id}/vote', 'POST', {'like': like})

    async def remove_vote(self, edit_id: int):
        return await self.method(f'{self._path}/{edit_id}/vote', 'DELETE')


class AnimeEdits(EditRequests):
    _path = '/edits/anime'

    async def create(self, anime_id: int, data: dict):
        return await self.method(self._path, 'POST', {'anime_id': anime_id, 'data': data})


class AnimeVideoEdits(EditRequests):
    """Video edit routes declared by the legacy source. Availability depends on the server."""

    _path = '/edits/anime-videos'

    async def create(
            self, anime_id: int, *, add_videos: Optional[Sequence[dict]] = None,
            delete_videos: Optional[Sequence[int]] = None, modify_videos: Optional[Sequence[dict]] = None,
    ):
        body = fields(
            anime_id=anime_id, add_videos=add_videos, delete_videos=delete_videos, modify_videos=modify_videos,
        )
        return await self.method(self._path, 'POST', body)


class Edits(IApiMethods):
    def __init__(self, api):
        super().__init__(api)
        self.anime = AnimeEdits(api)
        self.anime_videos = AnimeVideoEdits(api)

    async def list(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method('/edits', 'GET', fields(offset=offset, limit=limit))
