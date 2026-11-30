from typing import Optional, Sequence

from ._abs import IApiMethods, fields, segment


class Notifications(IApiMethods):
    async def list(
            self, *, limit: Optional[int] = None, offset: Optional[int] = None,
            types: Optional[Sequence[str]] = None, sub_types: Optional[Sequence[str]] = None,
    ):
        query = fields(limit=limit, offset=offset, type=types, sub_type=sub_types)
        return await self.method('/profile/notifications', 'GET', query)

    async def get_counts(self):
        return await self.method('/profile/notifications/counts', 'GET')

    async def mark_all_read(self):
        return await self.method('/profile/notifications/read', 'POST', type=bool)

    async def mark_read(self, notification_id: int):
        return await self.method(f'/profile/notifications/{notification_id}/read', 'POST', type=bool)

    async def delete_all(self):
        return await self.method('/profile/notifications', 'DELETE', type=bool)

    async def delete(self, notification_id: int):
        return await self.method(f'/profile/notifications/{notification_id}', 'DELETE', type=bool)


class Passkeys(IApiMethods):
    async def list(self):
        return await self.method('/profile/passkeys', 'GET')

    async def get_registration_options(self):
        return await self.method('/profile/passkeys/gen', 'GET')

    async def register(
            self, passkey_id: str, client_data_json: str, attestation_object: str, *,
            public_key_algorithm: Optional[int] = None, public_key: Optional[str] = None,
            authenticator_type: Optional[str] = None,
    ):
        response = fields(client_data_json=client_data_json, attestation_object=attestation_object,
                          public_key_algorithm=public_key_algorithm, public_key=public_key)
        body = fields(id=passkey_id, response=response, type=authenticator_type)
        return await self.method('/profile/passkeys', 'POST', body)

    async def get_authentication_options(self):
        return await self.method('/profile/passkeys/challenge', 'GET')

    async def authenticate(
            self, challenge_id: int, passkey_id: str, signature: str, client_data_json: str,
            authenticator_data: str, user_handle: str, *, need_json: bool = True,
    ):
        body = {
            'challenge_id': challenge_id, 'id': passkey_id, 'need_json': need_json,
            'response': {
                'signature': signature, 'client_data_json': client_data_json,
                'authenticator_data': authenticator_data, 'user_handle': user_handle,
            },
        }
        return await self.method('/profile/passkeys/auth', 'POST', body)

    async def delete(self, passkey_id: str):
        return await self.method(f'/profile/passkeys/{segment(passkey_id)}', 'DELETE')


class Profile(IApiMethods):
    def __init__(self, api):
        super().__init__(api)
        self.notifications = Notifications(api)
        self.passkeys = Passkeys(api)

    async def get(self):
        return await self.method('/profile', 'GET')

    async def update(
            self, *, sex: Optional[int] = None, bdate: Optional[str] = None, about: Optional[str] = None,
            notifications: Optional[dict[str, bool]] = None, lists_privacy: Optional[str] = None,
            profile_bg_img: Optional[int] = None, hide: Optional[dict[str, bool]] = None,
            text: Optional[dict[str, str]] = None, bg_color: Optional[int] = None,
    ):
        """Update settings. Nested dictionaries use the request field names from the API."""
        body = fields(
            sex=sex, bdate=bdate, about=about, notifications=notifications, lists_privacy=lists_privacy,
            profile_bg_img=profile_bg_img, hide=hide, text=text, bg_color=bg_color,
        )
        return await self.method('/profile', 'PATCH', body, type=bool)

    async def set_online(self, hash: Optional[str] = None):
        return await self.method('/profile/online', 'POST', fields(hash=hash), type=bool)

    async def login(self, login: str, password: str, *, captcha: Optional[str] = None, need_json: bool = True):
        """Sign in and request a token in the response by default."""
        body = fields(login=login, password=password, recaptcha_response=captcha, need_json=need_json)
        return await self.method('/profile/login', 'POST', body)

    async def logout(self):
        return await self.method('/profile/logout', 'POST', type=bool)

    async def refresh_token(self):
        return await self.method('/profile/token', 'GET')

    async def change_password(self, old_password: str, new_password: str, *, need_json: bool = True):
        body = {'old_password': old_password, 'new_password': new_password, 'need_json': need_json}
        return await self.method('/profile/password', 'PATCH', body)

    async def reset_password(self, email: str, captcha: str):
        return await self.method('/profile/reset-password', 'POST', {'email': email, 'recaptcha_response': captcha})

    async def verify_password_reset(self, user_id: int, token: str, new_password: str):
        body = {'id': user_id, 'token': token, 'new_password': new_password}
        return await self.method('/profile/reset-password-verify', 'POST', body)

    async def generate_avatars(self, prompt: str):
        return await self.method('/profile/avatar/gen', 'GET', {'prompt': prompt})

    async def get_discord_state(self, to: str):
        return await self.method('/profile/login/discord/state', 'GET', {'to': to})

    async def login_discord(self, data: dict, *, need_token: bool = True):
        return await self.method('/profile/login/discord', 'POST', {'data': data, 'need_token': need_token})

    async def unlink_discord(self):
        return await self.method('/profile/login/discord', 'DELETE', type=bool)

    async def get_vk_state(self, to: str):
        return await self.method('/profile/login/vk/state', 'GET', {'to': to})

    async def login_vk(self, data: dict, *, need_token: bool = True):
        return await self.method('/profile/login/vk', 'POST', {'data': data, 'need_token': need_token})

    async def unlink_vk(self):
        return await self.method('/profile/login/vk', 'DELETE')

    async def login_shikimori(self, code: str, redirect_uri: str):
        return await self.method('/profile/login/shiki', 'POST', {'code': code, 'redirect_uri': redirect_uri})

    async def unlink_shikimori(self):
        return await self.method('/profile/login/shiki', 'DELETE')

    async def login_telegram(self, data: dict, *, need_token: bool = True):
        return await self.method('/profile/login/tg', 'POST', {'data': data, 'need_token': need_token})

    async def unlink_telegram(self):
        return await self.method('/profile/login/tg', 'DELETE', type=bool)

    async def handle_shikimori_callback(self, code: Optional[str] = None):
        """Return the legacy OAuth callback response, including its redirect and cookie headers."""
        return await self.method(
            '/profile/authShiki', 'GET', fields(code=code), response_mode='bytes', allow_redirects=False,
        )

    async def handle_vk_login_callback(self, payload: str, state: str):
        """Pass the JSON payload and state from the legacy VK login callback."""
        return await self.method(
            '/profile/authVk', 'GET', {'payload': payload, 'state': state},
            response_mode='bytes', allow_redirects=False,
        )

    async def handle_vk_link_callback(self, payload: str, state: str):
        """Pass the JSON payload and state from the legacy VK account-linking callback."""
        return await self.method(
            '/profile/linkVk', 'GET', {'payload': payload, 'state': state},
            response_mode='bytes', allow_redirects=False,
        )

    async def get_waifu_image(self, host: str, name: str):
        return await self.method(
            f'/profile/waifu/{segment(host)}/{segment(name)}/', 'GET', response_mode='bytes',
        )
