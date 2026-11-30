from ..structs import AbsDict


class ITrailerJson(AbsDict):
    def __init__(self, data: dict, **kwargs):
        data = {**data, **kwargs}
        url = data.get('iframe_url') or ''
        if url.startswith('//'):
            data['iframe_url'] = 'https:' + url
        super().__init__(data)

    trailer_id: int
    anime_id: int
    iframe_url: str
    dubbing: str
    player: str
    number: str
