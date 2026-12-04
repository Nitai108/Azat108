import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.client.session.aiohttp import AiohttpSession

# --- НАСТРОЙКИ ---
# Токен берём из переменной окружения, чтобы не хранить в коде
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
FLYER_PATH = 'flyer.png'

# --- ИНИЦИАЛИЗАЦИЯ ---
logging.basicConfig(level=logging.INFO)

# Прокси для Telegram (ваш tgwsapiproxy)
from aiogram.client.telegram import TelegramAPIServer

# URL вашего Cloudflare Worker
PROXY_URL = "https://telegram-proxy.achratna.workers.dev"

# Создаём сессию с кастомным API-сервером
session = AiohttpSession(
    api=TelegramAPIServer.from_base(PROXY_URL)
)
bot = Bot(token=BOT_TOKEN, session=session)
dp = Dispatcher()

# --- ОБРАБОТЧИКИ ---

@dp.message(CommandStart())
async def cmd_start(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да, хочу приглашение!", callback_data="get_invite")]
    ])
    
    greeting_text = (
        "Здравствуйте! ❤️\n\n"
        "Приглашаем вас на авторский концерт молодого и талантливого артиста Азата Фазелзянова.\n\n"
        "Это будет особенная музыкальная встреча, где мы вместе погрузимся в атмосферу гармонии с собой и окружающим миром, наполним сердца любовью, теплом и благодарностью.\n\n"
        "Подарите себе возможность остановиться в предновогодней суете, побыть в моменте, почувствовать музыку сердцем и встретить Новый год наполненными, вдохновлёнными и счастливыми!\n\n"
        "📅 Дата: _Суббота_, 26 декабря, 16:00\n"
        "📍 Место: Казань, ул. Дубравная, 2Б. Вход с торца со стороны парка, 3 этаж\n\n"
        "🎁 Хотите получить бесплатное приглашение на концерт?\n\n"
        "Нажмите на кнопку ниже 👇"
    )
    
    await message.answer(greeting_text, reply_markup=keyboard, parse_mode="Markdown")

@dp.callback_query(F.data == "get_invite")
async def send_invite(callback: CallbackQuery):
    await callback.answer("Отправляю приглашение...")
    
    try:
        photo = FSInputFile(FLYER_PATH)
        caption = (
            "🎸 **Ваше приглашение на концерт Азата**\n\n"
            "Ждем вас!\n"
            "Покажите этот флаер на входе."
        )
        await callback.message.answer_photo(photo=photo, caption=caption, parse_mode="Markdown")
    except Exception as e:
        await callback.message.answer("Не удалось загрузить картинку флаера. Проверьте, что файл flyer.png лежит рядом с ботом.")
        logging.error(f"Ошибка отправки фото: {e}")

# --- ЗАПУСК ---
async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
