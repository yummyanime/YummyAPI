from typing import Optional

from ._abs import IApiMethods, fields, segment


class Pages(IApiMethods):
    async def get(self, page_type: str):
        return await self.method(f'/pages/{segment(page_type)}', 'GET')

    async def update(self, page_type: str, text_html: str):
        return await self.method(f'/pages/{segment(page_type)}', 'PUT', {'text_html': text_html})

    async def get_changes(self, page_type: str, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(f'/pages/{segment(page_type)}/changes', 'GET', fields(offset=offset, limit=limit))
