import asyncio
import logging
from pyrogram import Client
from pyrogram.errors import FloodWait

# --- НАСТРОЙКИ ---
# 1. Вставь токен бота от @BotFather (в кавычках)
BOT_TOKEN = "9054840973:AAHA6IUWF8Bap5N_33mU883iUqAbJ4-roto"

# 2. Вставь свои API ID (число, БЕЗ кавычек) и API HASH (строка, В КАВЫЧКАХ) с my.telegram.org
API_ID = 34461469 
API_HASH = "1d240cc99f231d5a376204d9d734ad0f"

# 3. ID канала
CHAT_ID = -1004306238403

# -----------------

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

async def main():
    # Подключаемся к Telegram
    async with Client(
        "my_bot", 
        api_id=API_ID, 
        api_hash=API_HASH, 
        bot_token=BOT_TOKEN, 
        in_memory=True
    ) as app:
        
        log.info("Бот запущен. Начинаю принимать старые заявки...")
        
        try:
            # ЭТА СТРОКА ЗАСТАВЛЯЕТ БОТА "УВИДЕТЬ" КАНАЛ
            await app.get_chat(CHAT_ID) 
            
            # А теперь одобряем
            result = await app.approve_all_chat_join_requests(chat_id=CHAT_ID)
            
            if result:
                log.info("✅ Команда на одобрение всех заявок успешно отправлена!")
            else:
                log.error("❌ Telegram вернул False.")
                
        except FloodWait as e:
            # Если Telegram говорит "слишком быстро", ждем и пробуем еще раз
            log.warning(f"⚠️ Telegram просит подождать {e.value} секунд. Ждём...")
            await asyncio.sleep(e.value)
            log.info("Пробую еще раз...")
            await app.approve_all_chat_join_requests(chat_id=CHAT_ID)
            log.info("✅ Попытка завершена.")
            
        except Exception as e:
            log.error(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())
