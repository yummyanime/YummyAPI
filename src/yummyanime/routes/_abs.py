import typing
from typing import Optional
from urllib.parse import quote

from ..structs import YummyAnswer

if typing.TYPE_CHECKING:
    from ..api import YummyApi

T = typing.TypeVar('T')


def fields(**values) -> dict:
    """Omit optional request fields so that the server can apply its defaults."""
    return {key: value for key, value in values.items() if value is not None}


def segment(value: typing.Union[str, int]) -> str:
    return quote(str(value), safe='')


class IApiMethods:
    def __init__(self, api: 'YummyApi'):
        self.api = api

    async def method(self, path: str, method: str, data: Optional[dict] = None,
                     type: typing.Type[T] = None, **options) -> YummyAnswer[T]:
        return await self.api.method(path, method, data, type=type, **options)
