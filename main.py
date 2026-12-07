import asyncio
import os
from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.sessions import StringSession
from telethon.tl.functions.messages import (
    GetChatInviteImportersRequest,
    HideChatJoinRequestRequest,
)
from telethon.tl.types import InputUserEmpty

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION_STRING = os.environ["SESSION_STRING"]
CHANNEL = os.environ["CHANNEL"]  # например: @my_channel или -1001234567890


async def main():
    channel_peer = int(CHANNEL) if CHANNEL.lstrip("-").isdigit() else CHANNEL

    async with TelegramClient(
        StringSession(SESSION_STRING), API_ID, API_HASH
    ) as client:
        entity = await client.get_entity(channel_peer)
        approved = 0

        while True:
            result = await client(
                GetChatInviteImportersRequest(
                    peer=entity,
                    requested=True,
                    offset_date=0,
                    offset_user=InputUserEmpty(),
                    limit=100,
                )
            )
            users = result.users
            if not users:
                break

            for user in users:
                try:
                    await client(
                        HideChatJoinRequestRequest(
                            peer=entity,
                            user_id=user,
                            approved=True,
                        )
                    )
                    approved += 1
                    if approved % 100 == 0:
                        print(f"Одобрено: {approved}", flush=True)
                    await asyncio.sleep(0.25)
                except FloodWaitError as e:
                    print(f"FloodWait {e.seconds} сек...", flush=True)
                    await asyncio.sleep(e.seconds + 1)

        print(f"Готово! Всего одобрено: {approved}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
