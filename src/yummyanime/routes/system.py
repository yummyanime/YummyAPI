from typing import Any, Literal, Mapping, Optional

from ._abs import IApiMethods, fields, segment

class System(IApiMethods):
    async def ping(self):
        return await self.method('/ping', 'GET')

    async def get_staff(self):
        return await self.method('/staff', 'GET')

    async def get_manga(self):
        return await self.method('/manga', 'GET')

    async def get_statistics(self, period: str = 'day'):
        return await self.method(f'/utils/stat/{segment(period)}', 'GET')

    async def get_diagnostic_country(self):
        return await self.method('/secret/test-aboba', 'GET', response_mode='json')

    async def get_diagnostic_headers(self):
        return await self.method('/secret/headers/return-12395833', 'GET', response_mode='json')

    async def get_swagger_spec(self):
        return await self.method('/swagger.json', 'GET', response_mode='json')

    async def get_swagger(self):
        return await self.method('/swagger', 'GET', response_mode='bytes')

    async def get_swagger_asset(self, filename: str):
        return await self.method(f'/{segment(filename)}', 'GET', response_mode='bytes')

    async def get_swagger_redirect(self, *, api_prefix: bool = False):
        path = '/api' if api_prefix else '/'
        return await self.method(path, 'GET', response_mode='bytes', allow_redirects=False)

    async def options(self, path: str, *, headers: Optional[Mapping[str, str]] = None):
        return await self.method(path, 'OPTIONS', headers=headers, response_mode='bytes')

    async def run_request(
            self, request_id: str, method: str, path: str, *, search_params: str = '',
            body: Any = None, headers: Optional[Mapping[str, str]] = None,
            response_mode: Literal['api', 'json', 'bytes'] = 'api',
    ):
        """Send an API request through the legacy run-request endpoint."""
        method = method.upper()
        envelope = fields(
            method=method, path=path, searchParams=search_params, body=body,
            headers=dict(headers) if headers is not None else None,
        )
        mode = 'head' if method == 'HEAD' and response_mode == 'api' else response_mode
        return await self.method(f'/assets/run-{segment(request_id)}.js', 'POST', envelope, response_mode=mode)
