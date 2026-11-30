from typing import Optional

from ._abs import IApiMethods, fields, segment


class Comments(IApiMethods):
    async def list(
            self, content_type: str, content_id: int, *, skip: Optional[int] = None,
            sort: Optional[str] = None, limit: Optional[int] = None,
    ):
        return await self.method(
            f'/comments/{segment(content_type)}/{content_id}', 'GET', fields(skip=skip, sort=sort, limit=limit),
        )

    async def create(
            self, content_type: str, content_id: int, text: str, *, reply_to_comment: Optional[int] = None,
            parent_comment: Optional[int] = None,
    ):
        body = fields(text=text, reply_to_comment=reply_to_comment, parent_comment=parent_comment)
        return await self.method(f'/comments/{segment(content_type)}/{content_id}', 'POST', body)

    async def get(self, comment_id: int):
        return await self.method(f'/comments/{comment_id}', 'GET')

    async def get_children(self, comment_id: int):
        return await self.method(f'/comments/{comment_id}/children', 'GET')

    async def get_history(self, comment_id: int):
        return await self.method(f'/comments/{comment_id}/history', 'GET')

    async def update(
            self, comment_id: int, *, text: Optional[str] = None, spoiler: Optional[bool] = None,
            reason: Optional[int] = None,
    ):
        return await self.method(f'/comments/{comment_id}', 'PATCH', fields(text=text, spoiler=spoiler, reason=reason))

    async def delete(
            self, comment_id: int, *, reason: Optional[int] = None, forever: Optional[int] = None,
            remove_children: Optional[int] = None,
    ):
        body = fields(reason=reason, forever=forever, remove_children=remove_children)
        return await self.method(f'/comments/{comment_id}', 'DELETE', body, type=bool)

    async def list_deleted(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method('/comments/deleted', 'GET', fields(offset=offset, limit=limit))

    async def restore(self, comment_id: int):
        return await self.method(f'/comments/{comment_id}/restore', 'POST', type=bool)

    async def vote(self, comment_id: int, action: int):
        return await self.method(f'/comments/{comment_id}/vote', 'PUT', {'action': action})

    async def remove_vote(self, comment_id: int):
        return await self.method(f'/comments/{comment_id}/vote', 'DELETE')

    async def get_voters(self, comment_id: int):
        return await self.method(f'/comments/{comment_id}/vote/users', 'GET')

    async def remove_user_vote(self, comment_id: int, user_id: int):
        return await self.method(f'/comments/{comment_id}/vote/moder', 'DELETE', params={'user_id': user_id})

    async def claim(self, comment_id: int, reason: int):
        return await self.method(f'/comments/{comment_id}/claim', 'PUT', {'why': reason}, type=bool)

    async def close_claim(self, comment_id: int):
        return await self.method(f'/comments/{comment_id}/claim', 'DELETE', type=bool)

    async def list_claimed(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method('/comments/claimed', 'GET', fields(offset=offset, limit=limit))
