import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.exceptions import TelegramRetryAfter, TelegramBadRequest

# --- Конфиг из переменных окружения Railway ---
BOT_TOKEN = "9054840973:AAHA6IUWF8Bap5N_33mU883iUqAbJ4-roto"
CHAT_ID = int(os.environ.get("CHAT_ID", "-1004306238403"))
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))  # твой личный Telegram ID

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Глобальный флаг, чтобы не запустить два процесса одновременно
is_running = False


async def approve_loop(message: Message):
    """Фоновый цикл приёма заявок."""
    global is_running
    is_running = True
    approved = 0
    errors = 0
    offset = 0

    await message.answer("🚀 Начал приём заявок в фоне. Буду логировать прогресс.")

    while True:
        try:
            requests = await bot.get_chat_join_requests(
                chat_id=CHAT_ID, limit=100, offset=offset
            )
        except TelegramRetryAfter as e:
            log.warning(f"FloodWait при получении: ждём {e.retry_after} сек")
            await asyncio.sleep(e.retry_after)
            continue
        except Exception as e:
            log.error(f"Ошибка получения заявок: {e}")
            await message.answer(f"❌ Ошибка получения заявок: {e}")
            break

        if not requests:
            log.info("Заявки закончились.")
            break

        for req in requests:
            try:
                await bot.approve_chat_join_request(
                    chat_id=CHAT_ID, user_id=req.user.id
                )
                approved += 1
                log.info(f"✅ Одобрен {req.user.id} (всего: {approved})")
            except TelegramRetryAfter as e:
                log.warning(f"FloodWait при одобрении: ждём {e.retry_after} сек")
                await asyncio.sleep(e.retry_after)
                try:
                    await bot.approve_chat_join_request(
                        chat_id=CHAT_ID, user_id=req.user.id
                    )
                    approved += 1
                except Exception as ex:
                    log.error(f"Не удалось одобрить {req.user.id}: {ex}")
                    errors += 1
            except TelegramBadRequest as e:
                # Например, заявка уже неактуальна — просто пропускаем
                log.warning(f"Пропуск {req.user.id}: {e}")
                errors += 1
            except Exception as e:
                log.error(f"Ошибка при одобрении {req.user.id}: {e}")
                errors += 1

            # Безопасная задержка между одобрениями
            await asyncio.sleep(1.5)

        offset += len(requests)
        log.info(f"Пачка обработана. Одобрено: {approved}, ошибок: {errors}")

    is_running = False
    await message.answer(
        f"🏁 ГОТОВО.\n✅ Одобрено: {approved}\n⚠️ Ошибок/пропусков: {errors}"
    )


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я бот для приёма заявок в канал.\n\n"
        "Команды:\n"
        "/approve_all — начать приём всех заявок\n"
        "/status — проверить, работает ли сейчас\n\n"
        f"Канал: {CHAT_ID}"
    )


@dp.message(Command("approve_all"))
async def cmd_approve_all(message: Message):
    global is_running
    if is_running:
        await message.answer("⏳ Уже идёт процесс приёма. Дождись окончания.")
        return
    # Запускаем в фоне, чтобы не блокировать бота
    asyncio.create_task(approve_loop(message))


@dp.message(Command("status"))
async def cmd_status(message: Message):
    await message.answer("🟢 Работаю." if is_running else "⚪️ Сейчас ничего не делаю.")


async def main():
    log.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
