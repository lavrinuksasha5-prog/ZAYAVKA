import asyncio
import os
from telethon import TelegramClient
from telethon.errors import FloodWaitError, RPCError, UserChannelsTooMuchError
from telethon.sessions import StringSession
from telethon.tl.functions.messages import (
    GetChatInviteImportersRequest,
    HideChatJoinRequestRequest,
)
from telethon.tl.types import InputUserEmpty

API_ID = int(os.environ["API_ID"].strip())
API_HASH = os.environ["API_HASH"].strip()
SESSION_STRING = os.environ["SESSION_STRING"].strip().strip('"').strip("'")
CHANNEL = os.environ["CHANNEL"].strip()


async def main():
    channel_peer = int(CHANNEL) if CHANNEL.lstrip("-").isdigit() else CHANNEL
    session = StringSession(SESSION_STRING)

    async with TelegramClient(session, API_ID, API_HASH) as client:
        entity = await client.get_entity(channel_peer)
        approved = 0
        skipped = 0
        skipped_ids = set()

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
            users = [u for u in result.users if u.id not in skipped_ids]
            if not users:
                break

            progressed = False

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
                    progressed = True
                    if approved % 100 == 0:
                        print(
                            f"Одобрено: {approved} | Пропущено: {skipped}",
                            flush=True,
                        )
                    await asyncio.sleep(0.25)
                except FloodWaitError as e:
                    print(f"FloodWait {e.seconds} сек...", flush=True)
                    await asyncio.sleep(e.seconds + 1)
                except UserChannelsTooMuchError:
                    skipped_ids.add(user.id)
                    skipped += 1
                    print(
                        f"Пропущен юзер {user.id} (лимит каналов). Всего пропущено: {skipped}",
                        flush=True,
                    )
                except RPCError as e:
                    skipped_ids.add(user.id)
                    skipped += 1
                    print(
                        f"Пропущен юзер {user.id} ({e}). Всего пропущено: {skipped}",
                        flush=True,
                    )

            # Если в пачке остались только те, кого не удалось добавить — выходим, чтобы не зациклиться
            if not progressed:
                break

        print(
            f"Готово! Всего одобрено: {approved}, пропущено: {skipped}",
            flush=True,
        )


if __name__ == "__main__":
    asyncio.run(main())
