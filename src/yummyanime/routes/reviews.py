from typing import Optional, Sequence, Union

from ._abs import IApiMethods, fields
from ..structs.review import IReviewFullJson, IReviewJsonList, ReviewsSortType


class Reviews(IApiMethods):
    async def list(
            self, *, offset: Optional[int] = None, limit: Optional[int] = None,
            sort: Optional[Union[ReviewsSortType, str]] = None, status: Optional[str] = None,
    ):
        query = fields(offset=offset, limit=limit, sort=sort, type=status)
        return await self.method('/reviews', 'GET', query, type=list[IReviewJsonList])

    async def get(self, review_id: int):
        return await self.method(f'/reviews/{review_id}', 'GET', type=IReviewFullJson)

    async def get_by_user(self, user_id: int, *, limit: Optional[int] = None, offset: Optional[int] = None,
                          status: Optional[str] = None):
        return await self.method(
            f'/users/{user_id}/reviews', 'GET', fields(limit=limit, offset=offset, type=status),
            type=list[IReviewJsonList],
        )

    async def create(
            self, anime_id: int, text: str, commentable: bool, *, rating_average: Optional[int] = None,
            rating_category: Optional[Sequence[dict]] = None,
    ):
        rating = fields(average=rating_average, category=rating_category)
        body = fields(anime_id=anime_id, text=text, commentable=commentable, rating=rating or None)
        return await self.method('/reviews', 'POST', body)

    async def update(
            self, review_id: int, *, anime_id: Optional[int] = None, text: Optional[str] = None,
            commentable: Optional[bool] = None, rating_average: Optional[int] = None,
            rating_category: Optional[Sequence[dict]] = None, published: Optional[int] = None,
            decline_comment: Optional[str] = None,
    ):
        rating = fields(average=rating_average, category=rating_category)
        body = fields(anime_id=anime_id, text=text, commentable=commentable, rating=rating or None,
                      published=published, decline_comment=decline_comment)
        return await self.method(f'/reviews/{review_id}', 'PATCH', body)

    async def delete(self, review_id: int):
        return await self.method(f'/reviews/{review_id}', 'DELETE', type=bool)

    async def vote(self, review_id: int, action: int):
        return await self.method(f'/reviews/{review_id}/vote', 'PUT', {'action': action})

    async def remove_vote(self, review_id: int):
        return await self.method(f'/reviews/{review_id}/vote', 'DELETE')
