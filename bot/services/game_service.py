from typing import List, Dict, Any, Optional, Tuple
from models.database import Database
from config import DEFAULT_ROUNDS, DEFAULT_PLACES, GAME_EMOJI


def calculate_points(game_type: str, dice_value: int) -> int:
    """
    Рассчитать очки в зависимости от типа игры и значения кубика.
    
    Telegram Dice значения:
    - ⚽ Football: 0-5
    - 🏀 Basketball: 0-5
    - 🎳 Bowling: 0-5 (сбитые кегли)
    - 🎲 Dice: 1-6
    
    Логика:
    - football/basketball: значение = очки (сколько попал)
    - bowling: очки = значению (сколько сбил)
    - dice: очки = значению кубика
    """
    if game_type == "bowling":
        # Сколько кеглей сбил = столько очков
        return dice_value
    elif game_type in ["football", "basketball"]:
        # Сколько попал = столько очков
        return dice_value
    else:
        # Dice - просто значение кубика
        return dice_value


class GameService:
    def __init__(self, db: Database):
        self.db = db

    async def set_game_type(self, chat_id: int, game_type: str, rounds: int = DEFAULT_ROUNDS, places: int = DEFAULT_PLACES) -> bool:
        """Установить тип игры и настройки."""
        if game_type not in GAME_EMOJI:
            return False
        await self.db.set_game_settings(chat_id, game_type, rounds, places)
        return True

    async def start_game(self, chat_id: int) -> Tuple[bool, str]:
        """Начать игру. Возвращает (успех, сообщение)."""
        players = await self.db.get_all_players(chat_id)
        if len(players) < 2:
            return False, "Нужно минимум 2 игрока для начала игры!"

        await self.db.set_game_active(chat_id, True)
        await self.db.update_game_state(chat_id, 1, 0)
        await self.db.reset_players_has_moved(chat_id)

        game_settings = await self.db.get_game_settings(chat_id)
        emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")

        return True, f"Игра началась! Всего {len(players)} игроков. Раунд 1/{game_settings['rounds']}"

    async def get_current_player(self, chat_id: int) -> Optional[Dict[str, Any]]:
        """Получить текущего игрока."""
        game_settings = await self.db.get_game_settings(chat_id)
        if not game_settings or not game_settings["is_active"]:
            return None

        players = await self.db.get_all_players(chat_id)
        if not players:
            return None

        index = game_settings["current_player_index"] % len(players)
        return players[index]

    async def process_move(self, chat_id: int, user_id: int, dice_value: int) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """
        Обработать ход игрока.
        Возвращает (успех, сообщение, информация о следующем игроке или None).
        """
        game_settings = await self.db.get_game_settings(chat_id)
        if not game_settings or not game_settings["is_active"]:
            return False, "Игра не активна!", None

        players = await self.db.get_all_players(chat_id)
        current_index = game_settings["current_player_index"] % len(players)
        current_player = players[current_index]

        if current_player["user_id"] != user_id:
            return False, f"Сейчас ход игрока @{current_player['username']}!", None

        if current_player["has_moved"]:
            return False, "Вы уже сделали ход в этом раунде!", None

        # Начисление очков согласно типу игры
        points = calculate_points(game_settings["game_type"], dice_value)
        new_score = current_player["score"] + points
        await self.db.update_player_score(chat_id, user_id, new_score)
        await self.db.set_player_moved(chat_id, user_id, True)

        # Проверка, все ли игроки походили
        all_players = await self.db.get_all_players(chat_id)
        all_moved = all(p["has_moved"] for p in all_players)

        if all_moved:
            # Переход к следующему раунду
            await self.db.reset_players_has_moved(chat_id)
            new_round = game_settings["current_round"] + 1

            if new_round > game_settings["rounds"]:
                # Игра окончена
                await self.db.set_game_active(chat_id, False)
                results = await self.get_results(chat_id)
                return True, f"Раунд {game_settings['current_round']}/{game_settings['rounds']} завершён!\n\n{results}", None
            else:
                await self.db.update_game_state(chat_id, new_round, 0)
                next_player = all_players[0]
                emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")
                return True, f"Раунд {game_settings['current_round']}/{game_settings['rounds']} завершён!\nНачинается раунд {new_round}/{game_settings['rounds']}!\nХод: @{next_player['username']}\nОтправь {emoji}", {"user_id": next_player["user_id"], "username": next_player["username"]}
        else:
            # Следующий игрок
            next_index = (current_index + 1) % len(players)
            next_player = players[next_index]
            await self.db.update_game_state(chat_id, game_settings["current_round"], current_index + 1)
            emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")
            return True, f"Ход: @{next_player['username']}\nОтправь {emoji}", {"user_id": next_player["user_id"], "username": next_player["username"]}

    async def get_results(self, chat_id: int, top_n: Optional[int] = None) -> str:
        """Получить результаты игры."""
        game_settings = await self.db.get_game_settings(chat_id)
        places = game_settings["places"] if game_settings else DEFAULT_PLACES
        if top_n:
            places = top_n

        players = await self.db.get_all_players(chat_id)
        # Сортировка по очкам (убывание)
        players.sort(key=lambda x: x["score"], reverse=True)

        # Проверка на ничью
        if len(players) >= 2:
            top_scores = [p["score"] for p in players[:places]]
            if len(set(top_scores)) < len(top_scores):
                # Есть ничья
                return await self._handle_tiebreak(chat_id, players[:places])

        # Формирование результатов
        result_lines = ["🏆 Результаты игры:\n"]
        for i, player in enumerate(players[:places], 1):
            medal = ["🥇", "🥈", "🥉"][i-1] if i <= 3 else f"{i}."
            result_lines.append(f"{medal} @{player['username']} — {player['score']} очков")

        return "\n".join(result_lines)

    async def _handle_tiebreak(self, chat_id: int, tied_players: List[Dict[str, Any]]) -> str:
        """Обработать ничью через переброс."""
        await self.db.clear_tiebreak_players(chat_id)

        for player in tied_players:
            await self.db.add_tiebreak_player(chat_id, player["user_id"], player["username"])

        players_str = ", ".join([f"@{p['username']}" for p in tied_players])
        game_settings = await self.db.get_game_settings(chat_id)
        emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")

        return f"⚔️ Ничья между: {players_str}\n\nНачинается переброс!\nХод: @{tied_players[0]['username']}\nОтправь {emoji}"

    async def process_tiebreak_move(self, chat_id: int, user_id: int, dice_value: int) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Обработать ход в перебросе."""
        tiebreak_players = await self.db.get_tiebreak_players(chat_id)
        if not tiebreak_players:
            return False, "Переброс не активен!", None

        # Находим текущего игрока (первый кто не ходил)
        current_player = None
        current_index = 0
        for i, player in enumerate(tiebreak_players):
            if not player["has_moved"]:
                current_player = player
                current_index = i
                break

        if not current_player:
            # Все походили, проверяем победителя
            tiebreak_players.sort(key=lambda x: x["score"], reverse=True)
            if len(tiebreak_players) >= 2 and tiebreak_players[0]["score"] == tiebreak_players[1]["score"]:
                # Снова ничья, сбрасываем и начинаем заново
                await self.db.reset_tiebreak_has_moved(chat_id)
                next_player = tiebreak_players[0]
                game_settings = await self.db.get_game_settings(chat_id)
                emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")
                return True, f"Снова ничья! Ещё один переброс.\nХод: @{next_player['username']}\nОтправь {emoji}", {"user_id": next_player["user_id"], "username": next_player["username"]}
            else:
                # Победитель определён
                winner = tiebreak_players[0]
                await self.db.clear_tiebreak_players(chat_id)
                return True, f"🏆 Победитель переброса: @{winner['username']} с {winner['score']} очками!", None

        if current_player["user_id"] != user_id:
            return False, f"Сейчас ход игрока @{current_player['username']}!", None

        # Начисление очков согласно типу игры
        game_settings = await self.db.get_game_settings(chat_id)
        points = calculate_points(game_settings["game_type"], dice_value)
        new_score = current_player["score"] + points
        await self.db.update_tiebreak_score(chat_id, user_id, new_score)
        await self.db.set_tiebreak_moved(chat_id, user_id, True)

        # Следующий игрок
        next_index = (current_index + 1) % len(tiebreak_players)
        if next_index == 0:
            # Все походили
            next_player = tiebreak_players[0]
        else:
            next_player = tiebreak_players[next_index]

        game_settings = await self.db.get_game_settings(chat_id)
        emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")
        return True, f"Ход: @{next_player['username']}\nОтправь {emoji}", {"user_id": next_player["user_id"], "username": next_player["username"]}

    async def get_game_status(self, chat_id: int) -> str:
        """Получить статус игры."""
        game_settings = await self.db.get_game_settings(chat_id)
        if not game_settings:
            return "Игра не настроена."

        players = await self.db.get_all_players(chat_id)
        emoji = GAME_EMOJI.get(game_settings["game_type"], "🎲")
        status = "🟢 Активна" if game_settings["is_active"] else "🔴 Не активна"

        status_lines = [
            f"🎮 Статус игры:",
            f"Тип: {emoji} {game_settings['game_type']}",
            f"Статус: {status}",
            f"Раунд: {game_settings['current_round']}/{game_settings['rounds']}",
            f"Игроков: {len(players)}",
            f"Мест: {game_settings['places']}"
        ]

        if game_settings["is_active"] and players:
            current_index = game_settings["current_player_index"] % len(players)
            current_player = players[current_index]
            status_lines.append(f"Ход: @{current_player['username']}")

        return "\n".join(status_lines)

    async def reset_game(self, chat_id: int):
        """Сбросить игру."""
        await self.db.set_game_active(chat_id, False)
        await self.db.reset_game_settings(chat_id)
        await self.db.clear_players(chat_id)
        await self.db.clear_tiebreak_players(chat_id)

    async def set_rounds(self, chat_id: int, rounds: int) -> bool:
        """Установить количество раундов."""
        if rounds < 1:
            return False
        game_settings = await self.db.get_game_settings(chat_id)
        if not game_settings:
            await self.db.set_game_settings(chat_id, "football", rounds, DEFAULT_PLACES)
        else:
            await self.db.set_game_settings(chat_id, game_settings["game_type"], rounds, game_settings["places"])
        return True

    async def set_places(self, chat_id: int, places: int) -> bool:
        """Установить количество призовых мест."""
        if places < 1:
            return False
        game_settings = await self.db.get_game_settings(chat_id)
        if not game_settings:
            await self.db.set_game_settings(chat_id, "football", DEFAULT_ROUNDS, places)
        else:
            await self.db.set_game_settings(chat_id, game_settings["game_type"], game_settings["rounds"], places)
        return True
