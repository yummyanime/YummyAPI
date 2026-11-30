import json
import unittest
from unittest.mock import patch

from aiohttp import web

from yummyanime import Format, YummyApi, YummyAPIError, YummyNotFoundError
from yummyanime.structs import AnimeTypesCountsResponse, IOneAnimeJson, UserRole, UserSort


class RestApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.requests = []
        self.responses = []
        app = web.Application()
        app.router.add_route('*', '/api/{path:.*}', self.handle_request)
        runner = web.AppRunner(app)
        await runner.setup()
        self.addAsyncCleanup(runner.cleanup)
        await web.TCPSite(runner, '127.0.0.1', 0).start()
        host, port = runner.addresses[0]
        self.api = YummyApi('test-application', api_gateway=f'http://{host}:{port}/api/', user_token='test-token')

    async def handle_request(self, request):
        self.requests.append({
            'method': request.method,
            'path': request.path,
            'raw_path': request.raw_path,
            'query': list(request.query.items()),
            'headers': request.headers,
            'body': await request.read(),
        })
        return self.responses.pop(0) if self.responses else web.json_response({'response': True})

    async def test_query_encoding_and_existing_models(self):
        self.responses.extend((
            web.json_response({'response': [{'anime_id': 5, 'title': 'Test'}]},
                              headers={'Server-Timing': 'db;dur=12'}),
            web.json_response({'response': [{'count': 8, 'type': {'value': 2, 'name': 'TV', 'shortname': 'TV'}}]}),
            web.json_response({'response': {'items': [], 'limit': 3, 'offset': 0}}),
        ))
        anime = await self.api.anime.filter(sort_forward=False, ids=[5, 7], offset=0)
        counts = await self.api.anime.get_type_counts()
        await self.api.users.filter(UserSort.ALPHABET, limit=3, groups=[UserRole.ADMIN, UserRole.EDITOR])

        self.assertIsInstance(anime.response[0], IOneAnimeJson)
        self.assertEqual(anime.timings[0].duration, .012)
        self.assertEqual(self.requests[0]['query'], [('sort_forward', '0'), ('ids', '5'), ('ids', '7'), ('offset', '0')])
        self.assertEqual(self.requests[0]['headers']['Authorization'], 'Bearer test-token')
        self.assertEqual(self.requests[0]['headers']['X-Application'], 'test-application')
        self.assertEqual(self.requests[1]['path'], '/api/anime/counts/types')
        self.assertIsInstance(counts.response[0], AnimeTypesCountsResponse)
        self.assertEqual(counts.response[0].type.value, 2)
        self.assertEqual(self.requests[2]['query'],
                         [('order_by', 'a_z'), ('limit', '3'), ('groups', 'admin'), ('groups', 'editor')])

    async def test_query_parameters_on_write_requests(self):
        await self.api.claims.update(6, status='waiting', comment='for review')
        await self.api.comments.remove_user_vote(17, 42)

        self.assertEqual(self.requests[0]['method'], 'PUT')
        self.assertEqual(self.requests[0]['path'], '/api/claims/6')
        self.assertEqual(self.requests[0]['query'], [('status', 'waiting'), ('comment', 'for review')])
        self.assertEqual(self.requests[0]['body'], b'')
        self.assertEqual(self.requests[1]['method'], 'DELETE')
        self.assertEqual(self.requests[1]['query'], [('user_id', '42')])
        self.assertEqual(self.requests[1]['body'], b'')

    async def test_fractional_ratings_video_times_and_user_roles(self):
        self.responses.extend((
            web.json_response({'response': [{'user': {'rating': 8.5}}, {'user': {'rating': 8}}]}),
            web.json_response({'response': [{'time': 12.4}]}),
            web.json_response({'response': {'roles': ['editorPlus', 'moderatorDeputy']}}),
        ))
        anime = (await self.api.anime.filter(limit=2)).response
        videos = (await self.api.bloggers.videos.list()).response
        user = (await self.api.users.get(1)).response

        self.assertEqual(anime[0].user.rating, 8.5)
        self.assertIsInstance(anime[1].user.rating, int)
        self.assertEqual(anime[1].user.rating, 8)
        self.assertEqual(videos[0].time, 12.4)
        self.assertEqual(user.roles, [UserRole.EDITOR_PLUS, UserRole.MODERATOR_DEPUTY])

    async def test_nested_json_and_delete_body(self):
        await self.api.profile.passkeys.authenticate(
            1, 'credential', 'signature', 'client-data', 'authenticator-data', 'owner', need_json=False,
        )
        await self.api.users.lists.clear(42, clear_ratings=False)
        await self.api.users.set_user_data(42, roles=[], about='')

        self.assertEqual(self.requests[0]['path'], '/api/profile/passkeys/auth')
        self.assertEqual(json.loads(self.requests[0]['body']), {
            'challenge_id': 1, 'id': 'credential', 'need_json': False,
            'response': {
                'signature': 'signature', 'client_data_json': 'client-data',
                'authenticator_data': 'authenticator-data', 'user_handle': 'owner',
            },
        })
        self.assertEqual(self.requests[1]['method'], 'DELETE')
        self.assertEqual(json.loads(self.requests[1]['body']), {'clear_ratings': False})
        self.assertEqual(self.requests[2]['path'], '/api/users/42')
        self.assertEqual(json.loads(self.requests[2]['body']), {'roles': [], 'about': ''})

    async def test_binary_uploads(self):
        self.responses.append(web.json_response({'response': {'link': '/images/sample.webp'}}))
        photo = b'\x00\xffimage'
        image = await self.api.images.upload_webp(photo)
        avatar = await self.api.users.upload_avatar(42, photo, content_type='image/png')

        self.assertEqual(image.response.link, '/images/sample.webp')
        self.assertTrue(avatar.response)
        self.assertEqual(self.requests[0]['method'], 'POST')
        self.assertEqual(self.requests[0]['path'], '/api/img/webp')
        self.assertEqual(self.requests[0]['headers']['Content-Type'], 'image/webp')
        self.assertEqual(self.requests[0]['body'], photo)
        self.assertEqual(self.requests[1]['method'], 'PUT')
        self.assertEqual(self.requests[1]['path'], '/api/users/42/avatar')
        self.assertEqual(self.requests[1]['headers']['Content-Type'], 'image/png')
        self.assertEqual(self.requests[1]['body'], photo)

    async def test_lookup_and_wrapped_head(self):
        self.responses.extend((
            web.json_response({'response': {'nickname': 'a/b ?'}}),
            web.Response(status=404),
            web.Response(status=200),
        ))
        user = await self.api.users.get(nickname='a/b ?', need_counts=True)
        missing = await self.api.users.check_exists(user_id=42)
        wrapped = await self.api.system.run_request(
            'test1', 'head', '/users/id1', search_params='a=1', headers={'Lang': 'en'},
        )

        self.assertEqual(user.response.nickname, 'a/b ?')
        self.assertEqual(self.requests[0]['raw_path'], '/api/users/a%2Fb%20%3F?need_counts=1')
        self.assertFalse(missing.response)
        self.assertEqual(missing.status, 404)
        self.assertTrue(wrapped.response)
        self.assertEqual(self.requests[2]['method'], 'POST')
        self.assertEqual(self.requests[2]['path'], '/api/assets/run-test1.js')
        self.assertEqual(json.loads(self.requests[2]['body']), {
            'method': 'HEAD', 'path': '/users/id1', 'searchParams': 'a=1', 'headers': {'Lang': 'en'},
        })

    async def test_direct_json_and_raw_responses(self):
        self.responses.extend((
            web.json_response({'paths': {'/ping': {}}}),
            web.Response(status=302, headers={'Location': '/swagger'}),
            web.Response(status=204, headers={'Allow': 'GET, HEAD, OPTIONS'}),
        ))
        spec = await self.api.system.get_swagger_spec()
        redirect = await self.api.system.get_swagger_redirect(api_prefix=True)
        options = await self.api.system.options('/ping')

        self.assertEqual(spec.response, {'paths': {'/ping': {}}})
        self.assertEqual(redirect.status, 302)
        self.assertEqual(redirect.headers['Location'], '/swagger')
        self.assertEqual(options.response, b'')
        self.assertEqual(options.headers['Allow'], 'GET, HEAD, OPTIONS')
        self.assertEqual(self.requests[2]['method'], 'OPTIONS')

    async def test_legacy_profile_callback_and_image(self):
        self.responses.extend((
            web.Response(status=301, headers={'Location': '/users/id42', 'Set-Cookie': 'yummy_token=test'}),
            web.Response(body=b'image'),
        ))
        auth = await self.api.profile.handle_shikimori_callback('code')
        image = await self.api.profile.get_waifu_image('i.waifu.pics', 'avatar.png')

        self.assertEqual(self.requests[0]['path'], '/api/profile/authShiki')
        self.assertEqual(self.requests[0]['query'], [('code', 'code')])
        self.assertEqual(auth.status, 301)
        self.assertEqual(auth.headers['Set-Cookie'], 'yummy_token=test')
        self.assertEqual(self.requests[1]['path'], '/api/profile/waifu/i.waifu.pics/avatar.png/')
        self.assertEqual(image.response, b'image')

    async def test_json5_scalar_and_null_responses(self):
        self.api = YummyApi('test-application', api_gateway=self.api.api_gateway, format=Format.JSON5)
        self.responses.extend((
            web.Response(text="{response: 'pong'}", content_type='application/json5'),
            web.Response(text='{response: null}', content_type='application/json5'),
        ))
        self.assertEqual((await self.api.system.ping()).response, 'pong')
        self.assertIsNone((await self.api.profile.unlink_vk()).response)
        self.assertEqual(self.requests[0]['headers']['Vary'], 'json5')

    async def test_errors_and_rate_limit_retry(self):
        self.responses.extend((
            web.Response(status=429),
            web.Response(status=429),
            web.json_response({'response': True}),
            web.json_response({'error': 'Denied', 'error_code': 42}, status=403),
            web.Response(status=404),
        ))
        with patch('yummyanime.api.asyncio.sleep') as sleep:
            await self.api.claims.update(1, status='waiting')
        self.assertEqual(sleep.await_count, 2)
        self.assertEqual([request['query'] for request in self.requests], [[('status', 'waiting')]] * 3)
        with self.assertRaises(YummyAPIError) as error:
            await self.api.profile.get()
        self.assertEqual(error.exception.status_code, 42)
        with self.assertRaises(YummyNotFoundError):
            await self.api.anime.get(1)
