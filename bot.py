import asyncio
import logging
from pyrogram import Client
from pyrogram.errors import FloodWait

BOT_TOKEN = "9054840973:AAHA6IUWF8Bap5N_33mU883iUqAbJ4-roto"
API_ID = 34461469
API_HASH = "1d240cc99f231d5a376204d9d734ad0f"
CHAT_ID = -1004306238403

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

async def main():
    # Убрали in_memory=True, сессия будет сохраняться на диск
    async with Client(
        "my_bot",
        api_id=API_ID,
        api_hash=API_HASH,
        bot_token=BOT_TOKEN,
    ) as app:
        log.info("Бот запущен. Сначала знакомлюсь с каналом...")
        
        try:
            # Сначала "встречаемся" с каналом, чтобы Pyrogram закешировал peer
            chat = await app.get_chat(CHAT_ID)
            log.info(f"✅ Канал найден: {chat.title} (ID: {chat.id})")
            
            # Теперь одобряем все заявки
            log.info("Начинаю принимать все заявки...")
            result = await app.approve_all_chat_join_requests(chat_id=CHAT_ID)
            
            if result:
                log.info("✅ Команда на одобрение всех заявок отправлена!")
            else:
                log.error("❌ Telegram вернул False, возможно заявок нет или недостаточно прав.")
                
        except FloodWait as e:
            log.warning(f"⚠️ FloodWait: ждём {e.value} секунд...")
            await asyncio.sleep(e.value)
            try:
                await app.approve_all_chat_join_requests(chat_id=CHAT_ID)
                log.info("✅ Принято после ожидания.")
            except Exception as ex:
                log.error(f"❌ Повторная попытка не удалась: {ex}")
                
        except Exception as e:
            log.error(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())
