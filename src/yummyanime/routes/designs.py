from typing import Optional

from ._abs import IApiMethods, fields
from ..structs.likes import ILikesJson


class Designs(IApiMethods):
    async def list(
            self, *, sort: Optional[str] = None, sort_forward: Optional[bool] = None,
            owner_id: Optional[int] = None, offset: Optional[int] = None, limit: Optional[int] = None,
    ):
        return await self.method(
            '/designs', 'GET', fields(sort=sort, sort_forward=sort_forward, owner_id=owner_id, offset=offset, limit=limit),
        )

    async def get(self, design_id: int):
        return await self.method(f'/designs/{design_id}', 'GET')

    async def create(self, title: str, data: dict[str, str], description: Optional[str] = None):
        return await self.method('/designs', 'POST', fields(title=title, data=data, description=description))

    async def update(
            self, design_id: int, *, data: Optional[dict[str, str]] = None,
            title: Optional[str] = None, description: Optional[str] = None,
    ):
        body = fields(data=data, title=title, description=description)
        return await self.method(f'/designs/{design_id}', 'PATCH', body, type=bool)

    async def delete(self, design_id: int):
        return await self.method(f'/designs/{design_id}', 'DELETE', type=bool)

    async def restore(self, design_id: int):
        return await self.method(f'/designs/{design_id}/restore', 'POST', type=bool)

    async def install(self, design_id: int):
        return await self.method(f'/designs/{design_id}/install', 'PUT')

    async def list_favorites(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method('/designs/favorites', 'GET', fields(offset=offset, limit=limit))

    async def add_favorite(self, design_id: int):
        return await self.method(f'/designs/{design_id}/favorite', 'PUT', type=bool)

    async def remove_favorite(self, design_id: int):
        return await self.method(f'/designs/{design_id}/favorite', 'DELETE', type=bool)

    async def vote(self, design_id: int, action: int):
        return await self.method(f'/designs/{design_id}/vote', 'PUT', {'action': action}, type=ILikesJson)

    async def remove_vote(self, design_id: int):
        return await self.method(f'/designs/{design_id}/vote', 'DELETE', type=ILikesJson)
