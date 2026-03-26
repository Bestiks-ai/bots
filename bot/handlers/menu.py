from aiogram import Router, types, F
from aiogram.filters import Command
from config import ADMIN_IDS
from keyboards.inline import get_main_keyboard, get_admin_keyboard, get_start_game_keyboard

menu_router = Router()

# Тексты для кнопок
HOW_TO_PLAY_TEXT = """
📖 **Как играть**

🎯 **Цель игры:** Набрать больше всех очков за несколько раундов.

📋 **Правила:**
1. Каждый раунд все игроки бросают кубик по очереди
2. Значение кубика добавляется к вашему счёту
3. После всех раундов определяется победитель

🎮 **Типы игр:**
• ⚽ Футбол — значение кубика = очки (0-5)
• 🏀 Баскетбол — значение кубика = очки (0-5)
• 🎳 Боулинг — сколько сбил = столько очков (0-5)
• 🎲 Кубик — значение кубика = очки (1-6)

🏆 **Победитель:** Игрок с наибольшим количеством очков!
"""

HOW_TO_JOIN_TEXT = """
🎮 **Как участвовать**

1️⃣ **Дождитесь начала игры:**
Администратор создаёт игру и публикует пост с регистрацией

2️⃣ **Нажмите кнопку «Участвовать»:**
В посте с регистрацией будет кнопка — нажмите её

3️⃣ **Или используйте команду:**
Отправьте `/join` в чат где идёт игра

4️⃣ **Дождитесь начала:**
Когда наберётся минимум 2 игрока, админ начнёт игру

5️⃣ **Следуйте очереди:**
Бот будет отмечать чей сейчас ход — отправляйте кубик!
"""

ABOUT_BOT_TEXT = """
ℹ️ **О боте**

🤖 **GameBot** — бот для проведения интерактивных игр в Telegram-чатах.

🎯 **Возможности:**
• Проведение турниров в группах
• Несколько типов игр на выбор
• Система очков и рейтинга
• Автоматическое определение победителя
• Переброс при ничьей

📊 **Команды для игроков:**
• `/join` — присоединиться к игре
• `/players` — список участников
• `/status` — статус текущей игры

⚙️ **Команды для админов:**
• `/set_game` — выбрать тип игры
• `/start_game` — начать регистрацию
• `/begin_game` — запустить игру
• `/reset` — сбросить игру

💡 **Совет:** Добавьте бота в свою группу и начните играть!
"""


def setup_menu_handlers():
    @menu_router.message(F.text.in_(["📖 Как играть", "🎮 Как участвовать", "ℹ️ О боте", "📊 Статистика", "⚙️ Настройки", "🎮 Запустить игру"]))
    async def handle_menu_buttons(message: types.Message):
        user_id = message.from_user.id
        is_admin = user_id in ADMIN_IDS
        
        if message.text == "📖 Как играть":
            await message.answer(HOW_TO_PLAY_TEXT.replace("**", ""))
        elif message.text == "🎮 Как участвовать":
            await message.answer(HOW_TO_JOIN_TEXT.replace("**", ""))
        elif message.text == "ℹ️ О боте":
            await message.answer(ABOUT_BOT_TEXT.replace("**", ""))
        elif message.text == "📊 Статистика":
            if is_admin:
                await message.answer("📊 Статистика будет доступна в следующей версии!")
            else:
                await message.answer("Эта команда доступна только администраторам.")
        elif message.text == "⚙️ Настройки":
            if is_admin:
                await message.answer("⚙️ Настройки будут доступны в следующей версии!")
            else:
                await message.answer("Эта команда доступна только администраторам.")
        elif message.text == "🎮 Запустить игру":
            if is_admin:
                await message.answer(
                    "🎮 **Запуск игры**\n\n"
                    "Выберите тип игры для начала:\n\n"
                    "• ⚽ Футбол\n"
                    "• 🏀 Баскетбол\n"
                    "• 🎳 Боулинг\n"
                    "• 🎲 Кубик\n\n"
                    "Или используйте команду /set_game",
                    reply_markup=get_start_game_keyboard()
                )
            else:
                await message.answer("🎮 Запускать игру могут только администраторы.\n\nИспользуйте кнопку «Участвовать» чтобы присоединиться к текущей игре!")

    @menu_router.message(Command("menu"))
    async def cmd_menu(message: types.Message):
        user_id = message.from_user.id
        is_admin = user_id in ADMIN_IDS
        
        if is_admin:
            await message.answer("🎮 Главное меню администратора:", reply_markup=get_admin_keyboard())
        else:
            await message.answer("🎮 Главное меню:", reply_markup=get_main_keyboard())

    return menu_router
