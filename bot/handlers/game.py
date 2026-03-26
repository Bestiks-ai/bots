from aiogram import Router, types, F
from aiogram.filters import Command
from models.database import Database
from services.game_service import GameService
from config import GAME_EMOJI

game_router = Router()


def setup_game_handlers(db: Database):
    """Настроить обработчики игровых событий."""
    game_service = GameService(db)

    @game_router.message(F.dice)
    async def handle_dice(message: types.Message):
        """Обработка броска кубика."""
        user_id = message.from_user.id
        dice = message.dice
        dice_value = dice.value
        dice_emoji = dice.emoji

        # Проверяем, активна ли игра
        game_settings = await db.get_game_settings(message.chat.id)
        if not game_settings or not game_settings["is_active"]:
            # Проверяем, не переброс ли это
            tiebreak_players = await db.get_tiebreak_players(message.chat.id)
            if tiebreak_players:
                # Это переброс
                success, msg, next_player = await game_service.process_tiebreak_move(
                    message.chat.id, user_id, dice_value
                )
                if success:
                    if next_player:
                        await message.answer(f"{dice_emoji} Выпало {dice_value}!\n\n{msg}")
                    else:
                        await message.answer(f"{dice_emoji} Выпало {dice_value}!\n\n{msg}")
                else:
                    await message.answer(f"❌ {msg}")
                return
            return

        # Проверяем тип кубика
        expected_emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")
        if dice_emoji != expected_emoji:
            await message.answer(f"❌ Сейчас нужно отправлять {expected_emoji}, а не {dice_emoji}")
            return

        success, msg, next_player = await game_service.process_move(
            message.chat.id, user_id, dice_value
        )

        if success:
            response = f"{dice_emoji} Выпало {dice_value}!\n\n{msg}"
            if next_player:
                response += f"\n\n👉 Ход: @{next_player['username']}\nОтправь {expected_emoji}"
            await message.answer(response)
        else:
            await message.answer(f"❌ {msg}")

    @game_router.message(Command("results"))
    async def cmd_results(message: types.Message):
        """Показать результаты текущей игры."""
        if not message.chat.type in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return

        results = await game_service.get_results(message.chat.id)
        await message.answer(results)

    return game_router
