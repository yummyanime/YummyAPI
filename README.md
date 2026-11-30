# YummyAnime API python

This is a wrapper around [yummyanime API](https://en.yummyani.me/api), written in Python async.

# Installation
```bash
pip install yummyanime
#OR using git
pip install git+https://github.com/yummyanime/YummyAPI
#OR using aur (on arch)
yay -S python-yummyanime
```

# Getting started
Before using the API, create DEV application [here](https://en.yummyani.me/dev/applications).

After that, start using it right away:

```python
import asyncio
from yummyanime import YummyApi, Format

api = YummyApi("your_client_id from https://en.yummyani.me/dev/applications", Format.JSON)


async def main(url: str):
    anime = await api.anime.get(url, need_videos=True)
    print("Friren's anime title: ", anime.response.title)
    video_kodik = next(i for i in anime.response.videos if "kodik." in i.iframe_url)
    qualities = await video_kodik.qualities(anime.response)
    print("Link to 720p: ", qualities.p720)

asyncio.run(main('provozhayushchaya-posledniy-put-friren'))
```

## REST API methods

Call endpoints through the matching `YummyApi` group, such as `api.comments`,
`api.collections`, `api.profile`, `api.users`, or `api.video`. Related
endpoints are grouped under attributes such as `api.users.lists` and
`api.profile.notifications`.

```python
catalog = await api.anime.get_catalog()
comments = await api.comments.list("anime", 1268, limit=10)
status = await api.users.check_exists(user_id=1)
```

Pass `user_token` to `YummyApi` for authenticated requests, or assign a token
returned by `api.profile.login(...)` to `api.token`. Each request returns a
`YummyAnswer` with `.response`, `.timings`, `.status`, and `.headers`.
Image upload methods accept bytes.

`api.bloggers.video` uses the deprecated singular path. Use
`api.bloggers.videos` for the current path. The methods under
`api.edits.anime_videos` require a server that registers the video edit routes.
