from typing import Optional

from ._abs import IApiMethods, fields


class DialogMessages(IApiMethods):
    async def list(self, dialog_id: int, *, start_from: Optional[int] = None, limit: Optional[int] = None):
        return await self.method(
            f'/dialogs/{dialog_id}/messages', 'GET', fields(start_from=start_from, limit=limit),
        )

    async def send(self, dialog_id: int, message: str, *, answer_msg_id: Optional[int] = None):
        return await self.method(
            f'/dialogs/{dialog_id}/messages', 'POST', fields(message=message, answer_msg_id=answer_msg_id),
        )

    async def mark_read(self, dialog_id: int):
        return await self.method(f'/dialogs/{dialog_id}/messages/read', 'POST')

    async def edit(self, message_id: int, new_text: str, *, reason_edition: Optional[str] = None):
        body = fields(new_text=new_text, reason_edition=reason_edition)
        return await self.method(f'/dialogs/messages/{message_id}', 'PUT', body)

    async def delete(self, message_id: int, reason: Optional[str] = None):
        return await self.method(f'/dialogs/messages/{message_id}', 'DELETE', fields(reason=reason))

    async def restore(self, message_id: int):
        return await self.method(f'/dialogs/messages/{message_id}/restore', 'POST')

    async def get_history(self, message_id: int):
        return await self.method(f'/dialogs/messages/{message_id}/history', 'GET')


class MessageClaims(IApiMethods):
    async def list(self, *, offset: Optional[int] = None, limit: Optional[int] = None, message_id: Optional[int] = None):
        return await self.method(
            '/dialogs/messages/claims', 'GET', fields(offset=offset, limit=limit, message_id=message_id),
        )

    async def create(self, message_id: int, reason: Optional[int] = None):
        return await self.method(
            f'/dialogs/messages/{message_id}/claim', 'POST', params=fields(reason=reason), type=bool,
        )

    async def approve(self, claim_id: int):
        return await self.method(f'/dialogs/messages/claims/{claim_id}/approve', 'POST', type=bool)

    async def reject(self, claim_id: int):
        return await self.method(f'/dialogs/messages/claims/{claim_id}/reject', 'POST', type=bool)

    async def argue(self, claim_id: int):
        return await self.method(f'/dialogs/messages/claims/{claim_id}/argue', 'POST', type=bool)

    async def restore(self, claim_id: int):
        return await self.method(f'/dialogs/messages/claims/{claim_id}/restore', 'POST', type=bool)


class Dialogs(IApiMethods):
    def __init__(self, api):
        super().__init__(api)
        self.messages = DialogMessages(api)
        self.claims = MessageClaims(api)

    async def list(
            self, *, offset: Optional[int] = None, limit: Optional[int] = None, need_uid: Optional[int] = None,
    ):
        return await self.method('/dialogs', 'GET', fields(offset=offset, limit=limit, need_uid=need_uid))

    async def get_moderation_history(self, *, offset: Optional[int] = None, limit: Optional[int] = None):
        return await self.method('/dialogs/moderation/history', 'GET', fields(offset=offset, limit=limit))

    async def ban(
            self, dialog_id: int, *, user_id: Optional[int] = None, reason: Optional[str] = None,
            unbandelta: Optional[int] = None,
    ):
        body = fields(user_id=user_id, reason=reason, unbandelta=unbandelta)
        return await self.method(f'/dialogs/{dialog_id}/ban', 'POST', body, type=bool)

    async def unban(self, dialog_id: int, *, user_id: Optional[int] = None):
        return await self.method(f'/dialogs/{dialog_id}/ban', 'DELETE', fields(user_id=user_id), type=bool)
