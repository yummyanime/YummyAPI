from typing import Optional, Sequence

from ._abs import IApiMethods, fields


class Claims(IApiMethods):
    async def list(
            self, *, offset: Optional[int] = None, limit: Optional[int] = None,
            content_type: Optional[str] = None, status: Optional[str] = None,
    ):
        return await self.method(
            '/claims', 'GET', fields(offset=offset, limit=limit, content_type=content_type, status=status),
        )

    async def create(
            self, content_id: int, *, comment: Optional[str] = None, reasons: Optional[Sequence[str]] = None,
            content_type: Optional[str] = None,
    ):
        return await self.method(
            '/claims', 'POST', fields(content_id=content_id, comment=comment, reasons=reasons, content_type=content_type),
        )

    async def update(self, claim_id: int, *, status: Optional[str] = None, comment: Optional[str] = None):
        return await self.method(f'/claims/{claim_id}', 'PUT', params=fields(status=status, comment=comment))


class Rules(IApiMethods):
    async def list(self):
        return await self.method('/rules', 'GET')

    async def create(
            self, code: str, title: str, text_html: str, duration: int, *, min_duration: int, max_duration: int,
    ):
        body = {
            'code': code, 'title': title, 'text_html': text_html, 'duration': duration,
            'durations': {'min': min_duration, 'max': max_duration},
        }
        return await self.method('/rules', 'POST', body)

    async def update(
            self, rule_id: int, *, code: Optional[str] = None, title: Optional[str] = None,
            text_html: Optional[str] = None, duration: Optional[int] = None,
            min_duration: Optional[int] = None, max_duration: Optional[int] = None,
    ):
        durations = fields(min=min_duration, max=max_duration)
        body = fields(code=code, title=title, text_html=text_html, duration=duration, durations=durations or None)
        return await self.method(f'/rules/{rule_id}', 'PATCH', body)

    async def delete(self, rule_id: int):
        return await self.method(f'/rules/{rule_id}', 'DELETE')
