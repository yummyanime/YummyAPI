from typing import Optional, Sequence

from ._abs import IApiMethods, fields


class Moderation(IApiMethods):
    async def get_scores(self):
        return await self.method('/moderation/scores', 'GET')

    async def update_scores(self, scores: dict[str, float], *, flag_type: str = 'text'):
        """Update thresholds using the server's category names as keys."""
        return await self.method('/moderation/scores', 'PATCH', params={**scores, 'flag_type': flag_type}, type=bool)

    async def get_flagged_content(self, content_type: str, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(
            '/moderation/flagged-content', 'GET', fields(content_type=content_type, offset=offset, limit=limit),
        )


class IpGroups(IApiMethods):
    async def list(
            self, *, tag: Optional[str] = None, offset: Optional[int] = None, limit: Optional[int] = None,
            ip_version: Optional[str] = None, country: Optional[Sequence[str]] = None,
    ):
        query = fields(tag=tag, offset=offset, limit=limit, ip_version=ip_version, country=country)
        return await self.method('/ip-groups', 'GET', query)

    async def get(self, group_id: int, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(f'/ip-groups/{group_id}', 'GET', fields(offset=offset, limit=limit))

    async def get_by_user(self, user_id: int, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(f'/ip-groups/user/{user_id}', 'GET', fields(offset=offset, limit=limit))

    async def update_tag(self, group_id: int, new_tag: str):
        return await self.method(f'/ip-groups/{group_id}', 'PUT', params={'new_tag': new_tag}, type=bool)
