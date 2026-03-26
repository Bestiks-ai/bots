from typing import List, Dict, Any, Optional, Tuple
from models.database import Database


class PlayerService:
    def __init__(self, db: Database):
        self.db = db

    async def join_game(self, chat_id: int, user_id: int, username: str) -> Tuple[bool, str]:
        """Добавить игрока в игру. Возвращает (успех, сообщение)."""
        game_settings = await self.db.get_game_settings(chat_id)
        if not game_settings:
            return False, "Игра ещё не настроена. Админ должен использовать /set_game"

        if game_settings["is_active"]:
            return False, "Игра уже активна. Нельзя присоединиться."

        exists = await self.db.player_exists(chat_id, user_id)
        if exists:
            return False, "Вы уже в игре!"

        await self.db.add_player(chat_id, user_id, username)
        return True, f"@{username} присоединился к игре!"

    async def get_players_list(self, chat_id: int) -> List[Dict[str, Any]]:
        """Получить список всех игроков."""
        return await self.db.get_all_players(chat_id)

    async def get_player_count(self, chat_id: int) -> int:
        """Получить количество игроков."""
        players = await self.db.get_all_players(chat_id)
        return len(players)

    async def reset_players(self, chat_id: int):
        """Очистить всех игроков."""
        await self.db.clear_players(chat_id)

    async def get_player(self, chat_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """Получить информацию об игроке."""
        return await self.db.get_player(chat_id, user_id)
