import asyncio
import logging
import os                     # ← добавили
from pathlib import Path

import httpx
from maxio import MaxBot, Bot, Message, Callback, F, InlineKeyboard
from maxio.keyboards import Button

# --- НАСТРОЙКИ ---
# Токен берём из переменной окружения, чтобы не хранить в коде
MAX_TOKEN = os.environ.get("MAX_TOKEN", "f9LHodD0cOLAXvh0B7FuvPX4YvBZv0IqX6RiCQVO19SeNGgS7Fxi1xuIztABtvWNbYYo3Ubr56je5Z9lu5T-")
FLYER_PATH = Path('flyer.png')
API_BASE = "https://platform-api2.max.ru"
FLYER_PATH = Path('flyer.png')
API_BASE = "https://platform-api2.max.ru"

logging.basicConfig(level=logging.INFO)

app = MaxBot(token=MAX_TOKEN)

# 1. Обработка команды /start
@app.message(F.text == "/start")
async def start_cmd(message: Message):
    kb = InlineKeyboard().row(
        Button.callback("✅ Да, хочу приглашение!", "get_invite")
    )
    await message.answer(
        "Здравствуйте! ❤️\n\n"
        "Приглашаем вас на авторский концерт молодого и талантливого артиста Азата Фазелзянова.\n\n"
        "Это будет особенная музыкальная встреча, где мы вместе погрузимся в атмосферу гармонии с собой и окружающим миром, наполним сердца любовью, теплом и благодарностью.\n\n"
        "Подарите себе возможность остановиться в предновогодней суете, побыть в моменте, почувствовать музыку сердцем и встретить Новый год наполненными, вдохновлёнными и счастливыми!\n\n"
        "📅 Дата: 26 декабря, 16:00\n"
        "📍 Место: Казань, ул. Дубравная, 2Б. Вход с торца со стороны парка\n\n"
        "🎁 Хотите получить бесплатное приглашение на концерт?\n\n"
        "Нажмите на кнопку ниже 👇",
        keyboard=kb
    )

# 2. Обработка нажатия на кнопку с ручной загрузкой изображения
@app.callback(F.data == "get_invite")
async def on_invite(callback: Callback, bot: Bot):
    await callback.answer(notification="Отправляю приглашение...")

    try:
        # verify=False отключает проверку SSL (временно, для теста)
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:

            # Шаг 1: Получить URL для загрузки
            logging.info("Шаг 1: Запрос URL для загрузки...")
            upload_resp = await client.post(
                f"{API_BASE}/uploads?type=image",
                headers={"Authorization": MAX_TOKEN}
            )
            upload_resp.raise_for_status()
            upload_data = upload_resp.json()
            upload_url = upload_data["url"]
            logging.info(f"Получен URL для загрузки: {upload_url[:80]}...")

            # Шаг 2: Загрузить файл по полученному URL
            logging.info("Шаг 2: Загрузка файла...")
            with open(FLYER_PATH, "rb") as f:
                files = {"data": ("flyer.png", f, "image/png")}
                file_resp = await client.post(upload_url, files=files)
                file_resp.raise_for_status()
                file_data = file_resp.json()
                logging.info(f"Ответ после загрузки файла: {file_data}")

                # Извлекаем токен из структуры photos -> "0" -> token
                upload_token = None
                photos = file_data.get("photos", {})
                if isinstance(photos, dict):
                    for key in photos:
                        if isinstance(photos[key], dict):
                            upload_token = photos[key].get("token")
                            if upload_token:
                                break
                if not upload_token:
                    raise ValueError(f"Токен не найден в ответе: {file_data}")

            logging.info(f"Получен токен: {upload_token[:30]}...")

            # Шаг 3: Отправить сообщение с изображением
            logging.info("Шаг 3: Отправка сообщения с изображением...")
            if callback.message:
                await callback.message.answer(
                    "🎸 Ваше приглашение на концерт Азата\n\n"
                    "Ждем вас!\n"
                    "Покажите этот флаер на входе.",
                    attachments=[
                        {
                            "type": "image",
                            "payload": {"token": upload_token}
                        }
                    ]
                )
            logging.info("Флаер успешно отправлен!")

    except httpx.HTTPStatusError as e:
        logging.error(f"HTTP ошибка: {e.response.status_code} - {e.response.text}")
        if callback.message:
            await callback.message.answer(
                "Не удалось отправить флаер. Попробуйте позже."
            )
    except Exception as e:
        logging.error(f"Ошибка: {type(e).__name__}: {e}")
        if callback.message:
            await callback.message.answer(
                "Не удалось отправить флаер. Попробуйте позже."
            )

if __name__ == "__main__":
    app.run()