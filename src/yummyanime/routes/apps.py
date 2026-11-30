from typing import Optional

from ._abs import IApiMethods, fields


class Apps(IApiMethods):
    async def list(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method('/apps', 'GET', fields(offset=offset, limit=limit))

    async def get(self, app_id: int):
        return await self.method(f'/apps/{app_id}', 'GET')

    async def create(self, name: str, description: Optional[str] = None):
        return await self.method('/apps', 'POST', fields(name=name, description=description))

    async def update(self, app_id: int, *, name: Optional[str] = None, description: Optional[str] = None):
        return await self.method(f'/apps/{app_id}', 'PATCH', fields(name=name, description=description), type=bool)

    async def delete(self, app_id: int):
        return await self.method(f'/apps/{app_id}', 'DELETE', type=bool)

    async def get_stats(self, app_id: int, period: str = '1d'):
        return await self.method(f'/apps/{app_id}/stat', 'GET', {'period': period})
