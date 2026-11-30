from typing import Optional, Sequence

from ._abs import IApiMethods, fields
from ..structs.post import IPostCategory, IPostJsonSmall


class Posts(IApiMethods):
    async def get_categories(self):
        return await self.method('/posts/categories', 'GET', type=list[IPostCategory])

    async def list(
            self, *, sort: Optional[str] = None, skip: Optional[int] = None, limit: Optional[int] = None,
            category: Optional[str] = None, anime_id: Optional[int] = None, user_id: Optional[int] = None,
            status: Optional[str] = None,
    ):
        query = fields(sort=sort, skip=skip, limit=limit, category=category, anime_id=anime_id,
                       user_id=user_id, status=status)
        return await self.method('/posts', 'GET', query, type=list[IPostJsonSmall])

    async def get(self, post_id: int):
        return await self.method(f'/posts/{post_id}', 'GET')

    async def create(self, title: str, text: str, category: int, *, anime_ids: Optional[Sequence[int]] = None):
        return await self.method('/posts', 'POST', fields(title=title, text=text, category=category, anime_ids=anime_ids))

    async def update(
            self, post_id: int, *, title: Optional[str] = None, text: Optional[str] = None,
            anime_ids: Optional[Sequence[int]] = None, category: Optional[int] = None,
            language: Optional[str] = None, status: Optional[str] = None,
    ):
        body = fields(title=title, text=text, anime_ids=anime_ids, category=category, language=language, status=status)
        return await self.method(f'/posts/{post_id}', 'PATCH', body, type=bool)

    async def delete(self, post_id: int):
        return await self.method(f'/posts/{post_id}', 'DELETE', type=bool)

    async def vote(self, post_id: int, action: int):
        return await self.method(f'/posts/{post_id}/vote', 'PUT', {'action': action})

    async def remove_vote(self, post_id: int):
        return await self.method(f'/posts/{post_id}/vote', 'DELETE')
