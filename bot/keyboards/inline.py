from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню для пользователей."""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [
        [KeyboardButton(text="📖 Как играть"), KeyboardButton(text="🎮 Как участвовать")],
        [KeyboardButton(text="ℹ️ О боте")]
    ]
    keyboard.add(*[btn for row in buttons for btn in row])
    return keyboard


def get_admin_keyboard() -> ReplyKeyboardMarkup:
    """Меню администратора."""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [
        [KeyboardButton(text="🎮 Запустить игру")],
        [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="⚙️ Настройки")],
        [KeyboardButton(text="📖 Как играть"), KeyboardButton(text="🎮 Как участвовать")],
        [KeyboardButton(text="ℹ️ О боте")]
    ]
    keyboard.add(*[btn for row in buttons for btn in row])
    return keyboard


def get_game_selection_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора типа игры."""
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton("⚽ Футбол", callback_data="game_football"),
        InlineKeyboardButton("🏀 Баскетбол", callback_data="game_basketball"),
        InlineKeyboardButton("🎳 Боулинг", callback_data="game_bowling"),
        InlineKeyboardButton("🎲 Кубик", callback_data="game_dice"),
    ]
    keyboard.add(*buttons)
    return keyboard


def get_join_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура с кнопкой «Участвовать»."""
    keyboard = InlineKeyboardMarkup(row_width=1)
    buttons = [
        InlineKeyboardButton("🎮 Участвовать", callback_data="join_game"),
    ]
    keyboard.add(*buttons)
    return keyboard


def get_instructions_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура с инструкциями для поста регистрации."""
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton("📖 Как играть", callback_data="info_how_to_play"),
        InlineKeyboardButton("🎮 Как участвовать", callback_data="info_how_to_join"),
    ]
    keyboard.add(*buttons)
    return keyboard


def get_start_game_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для поста с регистрацией (инструкции + участвовать)."""
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton("📖 Как играть", callback_data="info_how_to_play"),
        InlineKeyboardButton("🎮 Как участвовать", callback_data="info_how_to_join"),
    ]
    keyboard.row(InlineKeyboardButton("🎮 Участвовать", callback_data="join_game"))
    return keyboard


def get_yes_no_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура Да/Нет."""
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton("✅ Да", callback_data="yes"),
        InlineKeyboardButton("❌ Нет", callback_data="no"),
    ]
    keyboard.add(*buttons)
    return keyboard


def get_back_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура с кнопкой «Назад»."""
    keyboard = InlineKeyboardMarkup(row_width=1)
    buttons = [InlineKeyboardButton("◀️ Назад", callback_data="back")]
    keyboard.add(*buttons)
    return keyboard
