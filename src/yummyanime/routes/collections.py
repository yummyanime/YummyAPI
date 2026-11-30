from typing import Optional, Sequence

from ._abs import IApiMethods, fields


class Collections(IApiMethods):
    async def list(
            self, *, limit: Optional[int] = None, offset: Optional[int] = None, sort: Optional[str] = None,
            start_from: Optional[int] = None, owner_id: Optional[int] = None,
    ):
        return await self.method(
            '/collection', 'GET', fields(limit=limit, offset=offset, sort=sort, start_from=start_from, owner_id=owner_id),
        )

    async def get(self, collection_id: int, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(f'/collection/{collection_id}', 'GET', fields(offset=offset, limit=limit))

    async def create(
            self, title: str, description: str, *, language: Optional[str] = None,
            anime_ids: Optional[Sequence[int]] = None, public: Optional[bool] = None,
    ):
        body = fields(title=title, description=description, language=language, anime_ids=anime_ids, public=public)
        return await self.method('/collection', 'POST', body)

    async def update(
            self, collection_id: int, *, title: Optional[str] = None, description: Optional[str] = None,
            language: Optional[str] = None, anime_ids: Optional[Sequence[int]] = None, public: Optional[bool] = None,
    ):
        body = fields(title=title, description=description, language=language, anime_ids=anime_ids, public=public)
        return await self.method(f'/collection/{collection_id}', 'PATCH', body, type=bool)

    async def delete(self, collection_id: int):
        return await self.method(f'/collection/{collection_id}', 'DELETE', type=bool)

    async def vote(self, collection_id: int, action: int):
        return await self.method(f'/collection/{collection_id}/vote', 'PUT', {'action': action})

    async def remove_vote(self, collection_id: int):
        return await self.method(f'/collection/{collection_id}/vote', 'DELETE')
