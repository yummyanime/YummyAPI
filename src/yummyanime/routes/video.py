from typing import Optional, Sequence

from ._abs import IApiMethods, fields
from ..structs.feed import ILastWatchJson


class Video(IApiMethods):
    async def get_last_watches(self, watches: Optional[Sequence[str]] = None):
        return await self.method('/video/last-watches', 'GET', fields(watches=watches), type=list[ILastWatchJson])

    async def get_watch_history(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(
            '/video/watch-history', 'GET', fields(offset=offset, limit=limit), type=list[ILastWatchJson],
        )

    async def mark_watched(
            self, video_id: int, *, time: Optional[int] = None, date: Optional[int] = None,
            duration: Optional[int] = None, times: Optional[Sequence[int]] = None,
    ):
        body = fields(time=time, date=date, duration=duration, times=times)
        return await self.method(f'/video/{video_id}', 'PUT', body, type=bool)

    async def remove_watch(self, video_id: int):
        return await self.method(f'/video/{video_id}', 'DELETE', type=bool)

    async def remove_watches(self, video_ids: Sequence[int]):
        return await self.method('/video', 'DELETE', {'video_ids': video_ids}, type=bool)

    async def set_watches(self, videos: Sequence[dict]):
        return await self.method('/video', 'POST', {'videos': videos}, type=bool)

    async def subscribe(self, video_id: int):
        return await self.method(f'/video/{video_id}/subscribe', 'PUT', type=bool)

    async def unsubscribe(self, video_id: int):
        return await self.method(f'/video/{video_id}/subscribe', 'DELETE', type=bool)
