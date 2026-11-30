import asyncio
from collections.abc import Mapping
from enum import Enum
from typing import Any, Literal, Optional, get_args, get_origin

import aiohttp
import json5

from .enums import Format
from .exceptions import YummyAPIError, YummyError, YummyRateLimitError, YummyNotFoundError, YummyResponseParseFailed
from .routes import (
    Anime,
    Apps,
    Bloggers,
    Claims,
    Collections,
    Comments,
    Designs,
    Dialogs,
    Edits,
    Images,
    IpGroups,
    Moderation,
    Pages,
    Posts,
    Profile,
    Reviews,
    Rules,
    System,
    Users,
    Video,
)
from .structs import YummyAnswer, Timing, AbsDict

ResponseMode = Literal['api', 'json', 'bytes', 'head']


def _encode_query(params):
    def encode(value):
        if isinstance(value, Enum):
            value = value.value
        return int(value) if isinstance(value, bool) else value

    if not isinstance(params, Mapping):
        return params
    return {
        key: [encode(item) for item in value] if isinstance(value, (list, tuple)) else encode(value)
        for key, value in params.items()
        if value is not None
    }


class YummyApi:
    """Asynchronous client for the YummyAnime REST API."""

    def __init__(
            self,
            x_application_token: str,
            format: Format = Format.JSON,
            api_gateway='https://api.yani.tv',
            accept: str = 'image/avif,image/webp',
            custom_headers: dict = None,
            user_token: Optional[str] = None,
    ):
        """Use the application token and an optional user token to call the API gateway."""
        self._format = format
        self._x_application = x_application_token
        self.api_gateway = api_gateway
        self._accept = accept
        self._custom_headers = custom_headers or {}
        self.token = user_token
        self.anime = Anime(self)
        self.apps = Apps(self)
        self.bloggers = Bloggers(self)
        self.claims = Claims(self)
        self.collections = Collections(self)
        self.comments = Comments(self)
        self.designs = Designs(self)
        self.dialogs = Dialogs(self)
        self.edits = Edits(self)
        self.images = Images(self)
        self.ip_groups = IpGroups(self)
        self.moderation = Moderation(self)
        self.pages = Pages(self)
        self.posts = Posts(self)
        self.profile = Profile(self)
        self.reviews = Reviews(self)
        self.rules = Rules(self)
        self.system = System(self)
        self.users = Users(self)
        self.video = Video(self)

    async def method(
            self, path: str, method: str, data: Optional[dict] = None, retry_count: int = 3,
            type: Any = None, *, params=None, headers: Optional[Mapping[str, str]] = None,
            raw_body: Optional[bytes] = None, response_mode: ResponseMode = 'api',
            allow_redirects: bool = True,
    ) -> YummyAnswer:
        """Send a request. For GET and HEAD, ``data`` is a shortcut for ``params``.

        Other methods send ``data`` as JSON. Use ``raw_body`` for binary uploads.
        The default response mode parses the API envelope. Other modes read
        unwrapped JSON, bytes, or a HEAD response conveyed by another HTTP method.
        """
        method = method.upper()
        if method not in ('GET', 'HEAD', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS', 'TRACE', 'CONNECT'):
            raise ValueError(f'Invalid method: {method}')
        if method in ('GET', 'HEAD') and data is not None:
            if params is not None:
                raise ValueError('Supply either data or params for GET and HEAD')
            params, data = data, None
        if data is not None and raw_body is not None:
            raise ValueError('Supply either JSON data or a raw body')

        url = f'{self.api_gateway.rstrip("/")}{path}'
        query = _encode_query(params)
        async with aiohttp.ClientSession(headers=self._headers) as session:
            while True:
                async with session.request(
                        method, url, params=query, headers=headers, json=data, data=raw_body,
                        allow_redirects=allow_redirects,
                ) as resp:
                    if resp.status != 429:
                        return await self._parse_response(resp, type, response_mode)
                if retry_count <= 0:
                    raise YummyRateLimitError('Rate limit exceeded')
                retry_count -= 1
                await asyncio.sleep(5)

    @property
    def _headers(self):
        return {
            'X-Application': self._x_application,
            'Content-Type': 'application/json',
            'Accept': self._accept,
            'Vary': self._format.value,
            **self._custom_headers,
            **({'Authorization': f'Bearer {self.token}'} if self.token else {}),
        }

    async def _parse_response(self, resp: aiohttp.ClientResponse, response_type: Any,
                              mode: ResponseMode) -> YummyAnswer:
        def answer(data):
            timings = self._parse_server_timing(resp.headers.get('Server-Timing', ''))
            return YummyAnswer(data, timings, status=resp.status, headers=resp.headers)

        if mode == 'bytes':
            return answer(await resp.read())
        if resp.method == 'HEAD' or mode == 'head':
            return answer(resp.status == 200)
        if resp.status == 404:
            raise YummyNotFoundError('Not found')
        if resp.status == 204:
            return answer(None)

        try:
            if mode == 'json':
                ans = await resp.json()
                return answer(self._parse_type(ans, response_type) if response_type else ans)
            if self._format == Format.XML and resp.ok:
                raise YummyError('Xml response is not yet supported!')
            if self._format == Format.JSON5:
                ans = json5.loads(await resp.text())
            else:
                ans = await resp.json()
            if not isinstance(ans, dict):
                raise ValueError('Expected a JSON object in the API response')
        except Exception as e:
            raise YummyResponseParseFailed(e) from e

        if 'error' in ans:
            raise YummyAPIError(
                ans.get('error', ''), ans.get('error_code', 0), ans.get('error_title', 'Error'),
                ans.get('error_name', 'Undefined Error'), ans.get('suberror_code'),
            )

        return answer(self._parse_type(ans.get('response'), response_type))

    @staticmethod
    def _parse_server_timing(server_timing_header: str) -> list[Timing]:
        answers = []
        for component in server_timing_header.split(','):
            if not component.strip():
                continue
            name, *attributes = [part.strip() for part in component.split(';')]
            duration = next((i.removeprefix('dur=') for i in attributes if i.startswith('dur=')), '0')
            description = next((i.removeprefix('desc=').strip('"') for i in attributes if i.startswith('desc=')), '')
            answers.append(Timing(name, float(duration), description))
        return answers

    @staticmethod
    def _parse_type(ans: Any, response_type: Any):
        if ans is None:
            return None
        if isinstance(ans, list):
            element_type = None
            if response_type not in (None, list):
                if get_origin(response_type) is not list:
                    raise ValueError(f'Type {response_type} is not a list')
                (element_type,) = get_args(response_type) or (None,)
            return [YummyApi._parse_type(item, element_type) for item in ans]
        if response_type is not None:
            return response_type(ans)
        return AbsDict(ans) if isinstance(ans, dict) else ans
