from aiogram import Router, types, F
from aiogram.filters import Command, CommandStart
from config import ADMIN_IDS, DEFAULT_ROUNDS
from models.database import Database
from services.player_service import PlayerService
from services.game_service import GameService
from keyboards.inline import get_game_selection_keyboard, get_start_game_keyboard

commands_router = Router()

GAME_INFO = {
    "football": {"name": "Футбол ⚽", "description": "Забивайте голы! Значение кубика = ваши очки.", "emoji": "⚽"},
    "basketball": {"name": "Баскетбол 🏀", "description": "Попадайте в корзину! Значение кубика = ваши очки.", "emoji": "🏀"},
    "bowling": {"name": "Боулинг 🎳", "description": "Сбивайте кегли! Сколько сбили = столько очков.", "emoji": "🎳"},
    "dice": {"name": "Кубик 🎲", "description": "Бросайте кубик! Значение = ваши очки.", "emoji": "🎲"}
}


def setup_commands(db: Database):
    player_service = PlayerService(db)
    game_service = GameService(db)

    @commands_router.message(Command("join"))
    async def cmd_join(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        user = message.from_user
        username = user.username or f"user_{user.id}"
        success, msg = await player_service.join_game(chat_id=message.chat.id, user_id=user.id, username=username)
        if success:
            await message.answer(f"✅ {msg}")
        else:
            await message.answer(f"❌ {msg}")

    @commands_router.callback_query(F.data == "join_game")
    async def callback_join(callback: types.CallbackQuery):
        if not callback.message.chat.type in ["group", "supergroup"]:
            await callback.answer("Эта команда работает только в группах!", show_alert=True)
            return
        user = callback.from_user
        username = user.username or f"user_{user.id}"
        success, msg = await player_service.join_game(chat_id=callback.message.chat.id, user_id=user.id, username=username)
        if success:
            game_settings = await db.get_game_settings(callback.message.chat.id)
            if game_settings:
                players = await player_service.get_players_list(callback.message.chat.id)
                players_list = "\n".join([f"• @{p['username']}" for p in players])
                await callback.message.edit_text(
                    f"🎮 {GAME_INFO.get(game_settings['game_type'], {}).get('name', 'Игра')} — Регистрация\n\n"
                    f"📜 Условия: {GAME_INFO.get(game_settings['game_type'], {}).get('description', '')}\n"
                    f"📊 Раундов: {game_settings['rounds']} | Мест: {game_settings['places']}\n\n"
                    f"👥 Участники ({len(players)}):\n{players_list}\n\n"
                    f"Нажмите кнопку ниже чтобы участвовать 👇",
                    reply_markup=get_start_game_keyboard()
                )
            await callback.answer(f"✅ Вы присоединились!", show_alert=False)
        else:
            await callback.answer(f"❌ {msg}", show_alert=True)

    @commands_router.message(Command("players"))
    async def cmd_players(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        players = await player_service.get_players_list(message.chat.id)
        if not players:
            await message.answer("📭 Пока нет игроков. Используйте /join для участия.")
            return
        players_list = "\n".join([f"• @{p['username']} — {p['score']} очков" for p in players])
        await message.answer(f"👥 Игроки ({len(players)}):\n\n{players_list}")

    @commands_router.message(Command("status"))
    async def cmd_status(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        status = await game_service.get_game_status(message.chat.id)
        await message.answer(status)

    @commands_router.message(Command("set_game"))
    async def cmd_set_game(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        user_id = message.from_user.id
        if user_id not in ADMIN_IDS and not await db.is_admin(user_id):
            await message.answer("❌ Только админы могут использовать эту команду.")
            return
        await message.answer("🎮 Выберите тип игры:", reply_markup=get_game_selection_keyboard())

    @commands_router.callback_query(F.data.startswith("game_"))
    async def callback_game_select(callback: types.CallbackQuery):
        user_id = callback.from_user.id
        if user_id not in ADMIN_IDS and not await db.is_admin(user_id):
            await callback.answer("❌ Только админы могут использовать эту команду.", show_alert=True)
            return
        game_type = callback.data.replace("game_", "")
        success = await game_service.set_game_type(callback.message.chat.id, game_type)
        if success:
            await callback.message.answer(
                f"✅ Выбрана игра: {GAME_INFO.get(game_type, {}).get('name', game_type)}\n\n"
                f"📝 {GAME_INFO.get(game_type, {}).get('description', '')}\n\n"
                f"Теперь используйте /start_game для начала регистрации."
            )
        else:
            await callback.message.answer("❌ Ошибка при выборе игры.")
        await callback.answer()

    @commands_router.message(Command("start_game"))
    async def cmd_start_game(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        user_id = message.from_user.id
        if user_id not in ADMIN_IDS and not await db.is_admin(user_id):
            await message.answer("❌ Только админы могут использовать эту команду.")
            return
        game_settings = await db.get_game_settings(message.chat.id)
        if not game_settings:
            await message.answer("❌ Сначала выберите игру через /set_game")
            return
        await player_service.reset_players(message.chat.id)
        await game_service.reset_game(message.chat.id)
        await game_service.set_game_type(message.chat.id, game_settings["game_type"], game_settings["rounds"], game_settings["places"])
        game_name = GAME_INFO.get(game_settings["game_type"], {}).get("name", "Игра")
        description = GAME_INFO.get(game_settings["game_type"], {}).get("description", "")
        await message.answer(
            f"🎮 {game_name} — Регистрация открыта!\n\n"
            f"📜 Условия:\n{description}\n• Раундов: {game_settings['rounds']}\n• Призовых мест: {game_settings['places']}\n• Минимум игроков: 2\n\n"
            f"🏆 Награды:\n🥇 1 место — Победитель!\n🥈 2 место — Призёр!\n🥉 3 место — Почётное место!\n\n"
            f"👥 Сейчас участников: 0\n\n"
            f"Нажмите кнопку ниже чтобы участвовать 👇",
            reply_markup=get_start_game_keyboard()
        )

    @commands_router.message(Command("begin_game"))
    async def cmd_begin_game(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        user_id = message.from_user.id
        if user_id not in ADMIN_IDS and not await db.is_admin(user_id):
            await message.answer("❌ Только админы могут использовать эту команду.")
            return
        success, msg = await game_service.start_game(message.chat.id)
        if success:
            players = await player_service.get_players_list(message.chat.id)
            if len(players) < 2:
                await message.answer("❌ Нужно минимум 2 игрока для начала игры!")
                return
            game_settings = await db.get_game_settings(message.chat.id)
            from config import GAME_EMOJI
            emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")
            players_queue = "\n".join([f"{i+1}. @{p['username']}" for i, p in enumerate(players)])
            await message.answer(
                f"🎮 {msg}\n\n"
                f"📋 Очередь игроков:\n{players_queue}\n\n"
                f"👉 Ход: @{players[0]['username']}\n"
                f"Отправь {emoji}"
            )
        else:
            await message.answer(f"❌ {msg}")

    @commands_router.message(Command("reset"))
    async def cmd_reset(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        user_id = message.from_user.id
        if user_id not in ADMIN_IDS and not await db.is_admin(user_id):
            await message.answer("❌ Только админы могут использовать эту команду.")
            return
        await game_service.reset_game(message.chat.id)
        await message.answer("🔄 Игра сброшена. Используйте /set_game для настройки новой игры.")

    @commands_router.message(Command("add_admin"))
    async def cmd_add_admin(message: types.Message):
        user_id = message.from_user.id
        if user_id not in ADMIN_IDS and not await db.is_admin(user_id):
            await message.answer("❌ Только админы могут использовать эту команду.")
            return
        if not message.reply_to_message:
            await message.answer("❌ Ответьте на сообщение пользователя, которого хотите сделать админом.")
            return
        new_admin_id = message.reply_to_message.from_user.id
        new_admin_username = message.reply_to_message.from_user.username or f"user_{new_admin_id}"
        await db.add_admin(new_admin_id, new_admin_username)
        await message.answer(f"✅ @{new_admin_username} теперь админ!")

    @commands_router.message(Command("set_rounds"))
    async def cmd_set_rounds(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        user_id = message.from_user.id
        if user_id not in ADMIN_IDS and not await db.is_admin(user_id):
            await message.answer("❌ Только админы могут использовать эту команду.")
            return
        args = message.text.split()
        if len(args) < 2 or not args[1].isdigit():
            await message.answer("❌ Использование: /set_rounds <число>\nПример: /set_rounds 5")
            return
        rounds = int(args[1])
        success = await game_service.set_rounds(message.chat.id, rounds)
        if success:
            await message.answer(f"✅ Установлено {rounds} раундов.")
        else:
            await message.answer("❌ Ошибка при установке раундов.")

    @commands_router.message(Command("set_places"))
    async def cmd_set_places(message: types.Message):
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
        user_id = message.from_user.id
        if user_id not in ADMIN_IDS and not await db.is_admin(user_id):
            await message.answer("❌ Только админы могут использовать эту команду.")
            return
        args = message.text.split()
        if len(args) < 2 or not args[1].isdigit():
            await message.answer("❌ Использование: /set_places <число>\nПример: /set_places 3")
            return
        places = int(args[1])
        success = await game_service.set_places(message.chat.id, places)
        if success:
            await message.answer(f"✅ Установлено {places} призовых мест.")
        else:
            await message.answer("❌ Ошибка при установке мест.")

    return commands_router
