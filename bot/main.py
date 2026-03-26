import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from config import BOT_TOKEN, ADMIN_IDS
from models.database import Database
from handlers.commands import setup_commands
from handlers.game import setup_game_handlers
from handlers.menu import setup_menu_handlers
from keyboards.inline import get_main_keyboard, get_admin_keyboard

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


async def main():
    if not BOT_TOKEN:
        logging.error("BOT_TOKEN не найден! Создайте .env файл с токеном.")
        return

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    db = Database()
    await db.connect()

    for admin_id in ADMIN_IDS:
        await db.add_admin(admin_id, f"admin_{admin_id}")

    # Регистрация обработчиков
    setup_commands(db)
    setup_game_handlers(db)
    setup_menu_handlers()

    # Обработчик старта с меню
    @dp.message(Command("start"))
    async def cmd_start_with_menu(message: types.Message):
        user_id = message.from_user.id
        is_admin = user_id in ADMIN_IDS
        
        if is_admin:
            await message.answer(
                "👋 Привет! Я бот для интерактивных игр.\n\n"
                "🎮 Я администратор — могу создавать игры!\n\n"
                "Используйте меню или команды для управления.",
                reply_markup=get_admin_keyboard()
            )
        else:
            await message.answer(
                "👋 Привет! Я бот для интерактивных игр.\n\n"
                "🎮 Используйте меню ниже для навигации:",
                reply_markup=get_main_keyboard()
            )

    # Обработка кнопок инструкций
    @dp.callback_query(F.data == "info_how_to_play")
    async def callback_how_to_play(callback: types.CallbackQuery):
        text = (
            "📖 **Как играть**\n\n"
            "🎯 **Цель:** Набрать больше всех очков.\n\n"
            "📋 **Правила:**\n"
            "1. Каждый раунд игроки бросают кубик по очереди\n"
            "2. Значение добавляется к счёту\n"
            "3. После всех раундов — победитель!\n\n"
            "🎮 **Игры:**\n"
            "• ⚽ Футбол — значение = очки (0-5)\n"
            "• 🏀 Баскетбол — значение = очки (0-5)\n"
            "• 🎳 Боулинг — сбил = очки (0-5)\n"
            "• 🎲 Кубик — значение = очки (1-6)"
        )
        await callback.message.answer(text.replace("**", ""))
        await callback.answer()

    @dp.callback_query(F.data == "info_how_to_join")
    async def callback_how_to_join(callback: types.CallbackQuery):
        text = (
            "🎮 **Как участвовать**\n\n"
            "1️⃣ Админ создаёт игру\n"
            "2️⃣ Нажмите кнопку «Участвовать» в посте\n"
            "3️⃣ Или отправьте /join\n"
            "4️⃣ Дождитесь начала игры\n"
            "5️⃣ Бот вызовет вас — бросайте кубик!"
        )
        await callback.message.answer(text.replace("**", ""))
        await callback.answer()

    logging.info("Бот запущен...")
    await dp.start_polling(bot)
    await db.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Бот остановлен.")
