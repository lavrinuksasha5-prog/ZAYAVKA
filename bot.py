import asyncio
import logging
from pyrogram import Client
from pyrogram.errors import FloodWait

# ВСТАВЬ СВОЙ ТОКЕН СЮДА
BOT_TOKEN = "9054840973:AAHA6IUWF8Bap5N_33mU883iUqAbJ4-roto"
CHAT_ID = -1004306238403

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

async def main():
    # Pyrogram использует bot_token для авторизации
    async with Client("my_bot", bot_token=BOT_TOKEN, in_memory=True) as app:
        log.info("Бот запущен. Начинаю принимать ВСЕ старые заявки...")
        
        try:
            # Этот метод одобряет сразу ВСЕ висящие заявки
            result = await app.approve_all_chat_join_requests(chat_id=CHAT_ID)
            if result:
                log.info("✅ Все заявки успешно приняты!")
            else:
                log.error("❌ Не удалось принять заявки (вернулся False).")
        except FloodWait as e:
            log.warning(f"Telegram просит подождать {e.value} секунд. Ждём...")
            await asyncio.sleep(e.value)
            # Пробуем ещё раз после ожидания
            await app.approve_all_chat_join_requests(chat_id=CHAT_ID)
            log.info("✅ Принято после ожидания.")
        except Exception as e:
            log.error(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())
