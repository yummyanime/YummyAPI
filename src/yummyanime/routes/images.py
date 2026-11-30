from ._abs import IApiMethods, segment


class Images(IApiMethods):
    async def upload_avif(self, image: bytes):
        return await self.method('/img/avif', 'POST', raw_body=image, headers={'Content-Type': 'image/avif'})

    async def upload_webp(self, image: bytes):
        return await self.method('/img/webp', 'POST', raw_body=image, headers={'Content-Type': 'image/webp'})

    async def delete_avif(self, hash: str):
        return await self.method(f'/img/avif/{segment(hash)}', 'DELETE')

    async def delete_webp(self, hash: str):
        return await self.method(f'/img/webp/{segment(hash)}', 'DELETE')
