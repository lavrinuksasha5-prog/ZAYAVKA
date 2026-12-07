import asyncio
from telethon import TelegramClient
from telethon.tl.functions.messages import HideAllChatJoinRequestsRequest
from telethon.errors import FloodWaitError

# --- НАСТРОЙКИ ---
API_ID = 34461469          # твой api_id (число)
API_HASH = "1d240cc99f231d5a376204d9d734ad0f" # твой api_hash (строка)
PHONE = "+380996551689"    # номер аккаунта, который админ в канале
CHAT_ID = -1004306238403   # ID канала

async def main():
    client = TelegramClient("my_user_session", API_ID, API_HASH)
    await client.start(phone=PHONE)
    
    print("Аккаунт запущен. Принимаю ВСЕ заявки...")
    
    try:
        # approved=True означает ПРИНЯТЬ, а не отклонить
        await client(HideAllChatJoinRequestsRequest(
            peer=CHAT_ID,
            approved=True
        ))
        print("✅ Все заявки приняты. Бот ничего не отклонил.")
    except FloodWaitError as e:
        print(f"⚠️ Telegram просит подождать {e.seconds} секунд. Ждём...")
        await asyncio.sleep(e.seconds)
        # повтор после ожидания
        await client(HideAllChatJoinRequestsRequest(
            peer=CHAT_ID,
            approved=True
        ))
        print("✅ Принято после ожидания.")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())
