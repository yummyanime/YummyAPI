from typing import Iterable, Optional, Sequence, Union

from ._abs import IApiMethods, fields, segment
from ..structs import IUser, UserRole, UserSort, UsersResponse, YummyAnswer
from ..structs.post import IPostJsonSmall


class UserFriends(IApiMethods):
    async def list(self, user_id: int, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(f'/users/{user_id}/friends', 'GET', fields(offset=offset, limit=limit))

    async def get_list(
            self, user_id: int, list_id: str, *, offset: Optional[int] = None, limit: Optional[int] = None,
    ):
        """Get friends, followers, following, requests, or sent-requests."""
        return await self.method(
            f'/users/{user_id}/friends/{segment(list_id)}', 'GET', fields(offset=offset, limit=limit),
        )

    async def get_status(self, user_id: int, friend_id: int):
        return await self.method(f'/users/{user_id}/friends/{friend_id}', 'GET')

    async def add(self, user_id: int, friend_id: int):
        return await self.method(f'/users/{user_id}/friends/{friend_id}', 'PUT', type=bool)

    async def remove(self, user_id: int, friend_id: int):
        return await self.method(f'/users/{user_id}/friends/{friend_id}', 'DELETE', type=bool)


class UserLists(IApiMethods):
    async def list(self, user_id: int):
        return await self.method(f'/users/{user_id}/lists', 'GET')

    async def get(self, user_id: int, list_id: int):
        return await self.method(f'/users/{user_id}/lists/{list_id}', 'GET')

    async def get_subscriptions(self, user_id: int):
        return await self.method(f'/users/{user_id}/lists/subs', 'GET')

    async def add_many(self, user_id: int, animes: Sequence[dict]):
        """Add entries with an anime ``id``, a ``list`` ID, and an optional ``rate``."""
        return await self.method(f'/users/{user_id}/lists', 'POST', {'animes': animes}, type=bool)

    async def clear(self, user_id: int, *, clear_ratings: Optional[bool] = None):
        return await self.method(
            f'/users/{user_id}/lists', 'DELETE', fields(clear_ratings=clear_ratings), type=bool,
        )

    async def delete(self, user_id: int, list_id: int, *, clear_ratings: Optional[bool] = None):
        return await self.method(
            f'/users/{user_id}/lists/{list_id}', 'DELETE', fields(clear_ratings=clear_ratings), type=bool,
        )


class UserStats(IApiMethods):
    async def get_genres(self, user_id: int):
        return await self.method(f'/users/{user_id}/stats/genres', 'GET')

    async def get_ratings(self, user_id: int):
        return await self.method(f'/users/{user_id}/stats/ratings', 'GET')

    async def get_lists(self, user_id: int):
        return await self.method(f'/users/{user_id}/stats/lists', 'GET')

    async def get_types(self, user_id: int):
        return await self.method(f'/users/{user_id}/stats/types-v2', 'GET')


class Users(IApiMethods):
    def __init__(self, api):
        super().__init__(api)
        self.friends = UserFriends(api)
        self.lists = UserLists(api)
        self.stats = UserStats(api)

    @staticmethod
    def _lookup_path(user_id: Optional[int], nickname: Optional[str]) -> str:
        if user_id is not None:
            return f'/users/id{user_id}'
        if nickname:
            return f'/users/{segment(nickname)}'
        raise ValueError('You must specify either user id or nickname')

    async def get(
            self, user_id: Optional[int] = None, nickname: Optional[str] = None, *,
            need_counts: Optional[bool] = None,
    ) -> YummyAnswer[IUser]:
        return await self.method(self._lookup_path(user_id, nickname), 'GET', fields(need_counts=need_counts), type=IUser)

    async def check_exists(self, user_id: Optional[int] = None, nickname: Optional[str] = None) -> YummyAnswer[bool]:
        return await self.method(self._lookup_path(user_id, nickname), 'HEAD', type=bool)

    async def filter(
            self, sort: Optional[Union[UserSort, str]] = None, limit: Optional[int] = None,
            offset: Optional[int] = None, nickname: Optional[str] = None,
            groups: Optional[Iterable[Union[UserRole, str]]] = None, sex: Optional[str] = None, *,
            ip: Optional[str] = None, ipv6: Optional[str] = None,
    ) -> YummyAnswer[UsersResponse]:
        if groups is not None and not isinstance(groups, str):
            groups = [role.value if isinstance(role, UserRole) else role for role in groups]
        query = fields(order_by=sort, limit=limit, offset=offset, nickname=nickname, groups=groups, sex=sex,
                       ip=ip, ipv6=ipv6)
        return await self.method('/users', 'GET', query, type=UsersResponse)

    async def register(
            self, email: str, password: str, username: str, captcha: str, *,
            hash: Optional[str] = None, shiki: Optional[str] = None, vk: Optional[str] = None,
    ):
        body = fields(email=email, password=password, username=username, hash=hash, shiki=shiki, vk=vk,
                      **{'g-recaptcha-response': captcha})
        return await self.method('/users', 'POST', body)

    async def verify_registration(self, hash: str, *, need_token: bool = True):
        return await self.method('/users/registration-verify', 'POST', {'hash': hash, 'need_token': need_token})

    async def set_user_data(
            self, user_id: int, nickname: Optional[str] = None,
            roles: Optional[Iterable[Union[UserRole, str]]] = None, *, about: Optional[str] = None,
    ):
        if roles is not None:
            roles = [role.value if isinstance(role, UserRole) else role for role in roles]
        return await self.method(f'/users/{user_id}', 'PATCH', fields(nickname=nickname, roles=roles, about=about),
                                 type=bool)

    async def upload_avatar(self, user_id: int, image: bytes, *, content_type: str = 'application/octet-stream'):
        return await self.method(
            f'/users/{user_id}/avatar', 'PUT', raw_body=image, headers={'Content-Type': content_type}, type=bool,
        )

    async def upload_banner(self, user_id: int, image: bytes, *, content_type: str = 'application/octet-stream'):
        return await self.method(
            f'/users/{user_id}/banner', 'PUT', raw_body=image, headers={'Content-Type': content_type}, type=bool,
        )

    async def delete_avatar(self, user_id: int):
        return await self.method(f'/users/{user_id}/avatar', 'DELETE', type=bool)

    async def delete_banner(self, user_id: int):
        return await self.method(f'/users/{user_id}/banner', 'DELETE', type=bool)

    async def get_ban(self, user_id: int):
        return await self.method(f'/users/{user_id}/ban', 'GET')

    async def ban(self, user_id: int, *, reason: Optional[str] = None, until: Optional[int] = None):
        return await self.method(f'/users/{user_id}/ban', 'PUT', fields(reason=reason, until=until), type=bool)

    async def unban(self, user_id: int, reason: Optional[str] = None):
        return await self.method(f'/users/{user_id}/ban', 'DELETE', fields(reason=reason), type=bool)

    async def list_banned(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method('/users/banned', 'GET', fields(offset=offset, limit=limit))

    async def get_collections(self, user_id: int, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(f'/users/{user_id}/collections', 'GET', fields(offset=offset, limit=limit))

    async def get_posts(
            self, user_id: int, status: str = 'published', *, sort: Optional[str] = None,
            offset: Optional[int] = None, limit: Optional[int] = None,
    ):
        query = fields(status=status, sort=sort, offset=offset, limit=limit)
        return await self.method(f'/users/{user_id}/posts', 'GET', query, type=list[IPostJsonSmall])
