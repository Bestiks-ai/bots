import aiosqlite
import asyncpg
from typing import Optional, List, Dict, Any
from config import DATABASE_PATH, DATABASE_URL


class Database:
    def __init__(self):
        self._sqlite_conn = None
        self._pg_pool = None
        self._use_postgres = bool(DATABASE_URL)

    async def connect(self):
        if self._use_postgres:
            self._pg_pool = await asyncpg.create_pool(DATABASE_URL)
            await self._init_tables_pg()
        else:
            self._sqlite_conn = await aiosqlite.connect(DATABASE_PATH)
            await self._init_tables_sqlite()

    async def close(self):
        if self._pg_pool:
            await self._pg_pool.close()
        if self._sqlite_conn:
            await self._sqlite_conn.close()

    async def _init_tables_sqlite(self):
        await self._sqlite_conn.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                user_id INTEGER PRIMARY KEY,
                username TEXT
            )
        """)
        await self._sqlite_conn.execute("""
            CREATE TABLE IF NOT EXISTS players (
                chat_id INTEGER,
                user_id INTEGER,
                username TEXT,
                score INTEGER DEFAULT 0,
                has_moved BOOLEAN DEFAULT FALSE,
                PRIMARY KEY (chat_id, user_id)
            )
        """)
        await self._sqlite_conn.execute("""
            CREATE TABLE IF NOT EXISTS game_settings (
                chat_id INTEGER PRIMARY KEY,
                game_type TEXT DEFAULT 'football',
                rounds INTEGER DEFAULT 3,
                places INTEGER DEFAULT 3,
                is_active BOOLEAN DEFAULT FALSE,
                current_round INTEGER DEFAULT 1,
                current_player_index INTEGER DEFAULT 0
            )
        """)
        await self._sqlite_conn.execute("""
            CREATE TABLE IF NOT EXISTS tiebreak_players (
                chat_id INTEGER,
                user_id INTEGER,
                username TEXT,
                score INTEGER DEFAULT 0,
                has_moved BOOLEAN DEFAULT FALSE,
                PRIMARY KEY (chat_id, user_id)
            )
        """)
        await self._sqlite_conn.commit()

    async def _init_tables_pg(self):
        async with self._pg_pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS admins (
                    user_id BIGINT PRIMARY KEY,
                    username TEXT
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS players (
                    chat_id BIGINT,
                    user_id BIGINT,
                    username TEXT,
                    score INTEGER DEFAULT 0,
                    has_moved BOOLEAN DEFAULT FALSE,
                    PRIMARY KEY (chat_id, user_id)
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS game_settings (
                    chat_id BIGINT PRIMARY KEY,
                    game_type TEXT DEFAULT 'football',
                    rounds INTEGER DEFAULT 3,
                    places INTEGER DEFAULT 3,
                    is_active BOOLEAN DEFAULT FALSE,
                    current_round INTEGER DEFAULT 1,
                    current_player_index INTEGER DEFAULT 0
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS tiebreak_players (
                    chat_id BIGINT,
                    user_id BIGINT,
                    username TEXT,
                    score INTEGER DEFAULT 0,
                    has_moved BOOLEAN DEFAULT FALSE,
                    PRIMARY KEY (chat_id, user_id)
                )
            """)

    # Админы
    async def add_admin(self, user_id: int, username: str):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute(
                    "INSERT INTO admins (user_id, username) VALUES ($1, $2) ON CONFLICT (user_id) DO UPDATE SET username = $2",
                    user_id, username
                )
        else:
            await self._sqlite_conn.execute(
                "INSERT OR REPLACE INTO admins (user_id, username) VALUES (?, ?)",
                (user_id, username)
            )
            await self._sqlite_conn.commit()

    async def is_admin(self, user_id: int) -> bool:
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                result = await conn.fetchval("SELECT 1 FROM admins WHERE user_id = $1", user_id)
                return result is not None
        else:
            cursor = await self._sqlite_conn.execute("SELECT 1 FROM admins WHERE user_id = ?", (user_id,))
            return await cursor.fetchone() is not None

    # Игроки
    async def add_player(self, chat_id: int, user_id: int, username: str):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute(
                    "INSERT INTO players (chat_id, user_id, username, score, has_moved) VALUES ($1, $2, $3, 0, FALSE) ON CONFLICT (chat_id, user_id) DO NOTHING",
                    chat_id, user_id, username
                )
        else:
            await self._sqlite_conn.execute(
                "INSERT OR IGNORE INTO players (chat_id, user_id, username, score, has_moved) VALUES (?, ?, ?, 0, FALSE)",
                (chat_id, user_id, username)
            )
            await self._sqlite_conn.commit()

    async def remove_player(self, chat_id: int, user_id: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("DELETE FROM players WHERE chat_id = $1 AND user_id = $2", chat_id, user_id)
        else:
            await self._sqlite_conn.execute("DELETE FROM players WHERE chat_id = ? AND user_id = ?", (chat_id, user_id))
            await self._sqlite_conn.commit()

    async def get_player(self, chat_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                row = await conn.fetchrow("SELECT user_id, username, score, has_moved FROM players WHERE chat_id = $1 AND user_id = $2", chat_id, user_id)
                if row:
                    return {"user_id": row[0], "username": row[1], "score": row[2], "has_moved": bool(row[3])}
                return None
        else:
            cursor = await self._sqlite_conn.execute(
                "SELECT user_id, username, score, has_moved FROM players WHERE chat_id = ? AND user_id = ?",
                (chat_id, user_id)
            )
            row = await cursor.fetchone()
            if row:
                return {"user_id": row[0], "username": row[1], "score": row[2], "has_moved": bool(row[3])}
            return None

    async def get_all_players(self, chat_id: int) -> List[Dict[str, Any]]:
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                rows = await conn.fetch("SELECT user_id, username, score, has_moved FROM players WHERE chat_id = $1", chat_id)
                return [{"user_id": r[0], "username": r[1], "score": r[2], "has_moved": bool(r[3])} for r in rows]
        else:
            cursor = await self._sqlite_conn.execute(
                "SELECT user_id, username, score, has_moved FROM players WHERE chat_id = ?",
                (chat_id,)
            )
            rows = await cursor.fetchall()
            return [{"user_id": r[0], "username": r[1], "score": r[2], "has_moved": bool(r[3])} for r in rows]

    async def player_exists(self, chat_id: int, user_id: int) -> bool:
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                result = await conn.fetchval("SELECT 1 FROM players WHERE chat_id = $1 AND user_id = $2", chat_id, user_id)
                return result is not None
        else:
            cursor = await self._sqlite_conn.execute(
                "SELECT 1 FROM players WHERE chat_id = ? AND user_id = ?",
                (chat_id, user_id)
            )
            return await cursor.fetchone() is not None

    async def update_player_score(self, chat_id: int, user_id: int, score: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("UPDATE players SET score = $1 WHERE chat_id = $2 AND user_id = $3", score, chat_id, user_id)
        else:
            await self._sqlite_conn.execute(
                "UPDATE players SET score = ? WHERE chat_id = ? AND user_id = ?",
                (score, chat_id, user_id)
            )
            await self._sqlite_conn.commit()

    async def set_player_moved(self, chat_id: int, user_id: int, has_moved: bool):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("UPDATE players SET has_moved = $1 WHERE chat_id = $2 AND user_id = $3", has_moved, chat_id, user_id)
        else:
            await self._sqlite_conn.execute(
                "UPDATE players SET has_moved = ? WHERE chat_id = ? AND user_id = ?",
                (has_moved, chat_id, user_id)
            )
            await self._sqlite_conn.commit()

    async def reset_players_has_moved(self, chat_id: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("UPDATE players SET has_moved = FALSE WHERE chat_id = $1", chat_id)
        else:
            await self._sqlite_conn.execute("UPDATE players SET has_moved = FALSE WHERE chat_id = ?", (chat_id,))
            await self._sqlite_conn.commit()

    async def clear_players(self, chat_id: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("DELETE FROM players WHERE chat_id = $1", chat_id)
        else:
            await self._sqlite_conn.execute("DELETE FROM players WHERE chat_id = ?", (chat_id,))
            await self._sqlite_conn.commit()

    # Настройки игры
    async def set_game_settings(self, chat_id: int, game_type: str, rounds: int, places: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO game_settings (chat_id, game_type, rounds, places, is_active, current_round, current_player_index)
                    VALUES ($1, $2, $3, $4, FALSE, 1, 0)
                    ON CONFLICT (chat_id) DO UPDATE SET game_type = $2, rounds = $3, places = $4
                """, chat_id, game_type, rounds, places)
        else:
            await self._sqlite_conn.execute(
                """INSERT OR REPLACE INTO game_settings (chat_id, game_type, rounds, places, is_active, current_round, current_player_index)
                   VALUES (?, ?, ?, ?, FALSE, 1, 0)""",
                (chat_id, game_type, rounds, places)
            )
            await self._sqlite_conn.commit()

    async def get_game_settings(self, chat_id: int) -> Optional[Dict[str, Any]]:
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                row = await conn.fetchrow(
                    "SELECT game_type, rounds, places, is_active, current_round, current_player_index FROM game_settings WHERE chat_id = $1",
                    chat_id
                )
                if row:
                    return {
                        "game_type": row[0],
                        "rounds": row[1],
                        "places": row[2],
                        "is_active": bool(row[3]),
                        "current_round": row[4],
                        "current_player_index": row[5]
                    }
                return None
        else:
            cursor = await self._sqlite_conn.execute(
                "SELECT game_type, rounds, places, is_active, current_round, current_player_index FROM game_settings WHERE chat_id = ?",
                (chat_id,)
            )
            row = await cursor.fetchone()
            if row:
                return {
                    "game_type": row[0],
                    "rounds": row[1],
                    "places": row[2],
                    "is_active": bool(row[3]),
                    "current_round": row[4],
                    "current_player_index": row[5]
                }
            return None

    async def set_game_active(self, chat_id: int, is_active: bool):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("UPDATE game_settings SET is_active = $1 WHERE chat_id = $2", is_active, chat_id)
        else:
            await self._sqlite_conn.execute(
                "UPDATE game_settings SET is_active = ? WHERE chat_id = ?",
                (is_active, chat_id)
            )
            await self._sqlite_conn.commit()

    async def update_game_state(self, chat_id: int, current_round: int, current_player_index: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute(
                    "UPDATE game_settings SET current_round = $1, current_player_index = $2 WHERE chat_id = $3",
                    current_round, current_player_index, chat_id
                )
        else:
            await self._sqlite_conn.execute(
                "UPDATE game_settings SET current_round = ?, current_player_index = ? WHERE chat_id = ?",
                (current_round, current_player_index, chat_id)
            )
            await self._sqlite_conn.commit()

    async def reset_game_settings(self, chat_id: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO game_settings (chat_id, game_type, rounds, places, is_active, current_round, current_player_index)
                    VALUES ($1, 'football', 3, 3, FALSE, 1, 0)
                    ON CONFLICT (chat_id) DO UPDATE SET game_type = 'football', rounds = 3, places = 3, is_active = FALSE, current_round = 1, current_player_index = 0
                """, chat_id)
        else:
            await self._sqlite_conn.execute(
                """INSERT OR REPLACE INTO game_settings (chat_id, game_type, rounds, places, is_active, current_round, current_player_index)
                   VALUES (?, 'football', 3, 3, FALSE, 1, 0)""",
                (chat_id,)
            )
            await self._sqlite_conn.commit()

    # Игроки для переброса (ничья)
    async def add_tiebreak_player(self, chat_id: int, user_id: int, username: str):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO tiebreak_players (chat_id, user_id, username, score, has_moved)
                    VALUES ($1, $2, $3, 0, FALSE)
                    ON CONFLICT (chat_id, user_id) DO UPDATE SET score = 0, has_moved = FALSE
                """, chat_id, user_id, username)
        else:
            await self._sqlite_conn.execute(
                """INSERT OR REPLACE INTO tiebreak_players (chat_id, user_id, username, score, has_moved)
                   VALUES (?, ?, ?, 0, FALSE)""",
                (chat_id, user_id, username)
            )
            await self._sqlite_conn.commit()

    async def get_tiebreak_players(self, chat_id: int) -> List[Dict[str, Any]]:
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                rows = await conn.fetch("SELECT user_id, username, score, has_moved FROM tiebreak_players WHERE chat_id = $1", chat_id)
                return [{"user_id": r[0], "username": r[1], "score": r[2], "has_moved": bool(r[3])} for r in rows]
        else:
            cursor = await self._sqlite_conn.execute(
                "SELECT user_id, username, score, has_moved FROM tiebreak_players WHERE chat_id = ?",
                (chat_id,)
            )
            rows = await cursor.fetchall()
            return [{"user_id": r[0], "username": r[1], "score": r[2], "has_moved": bool(r[3])} for r in rows]

    async def clear_tiebreak_players(self, chat_id: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("DELETE FROM tiebreak_players WHERE chat_id = $1", chat_id)
        else:
            await self._sqlite_conn.execute("DELETE FROM tiebreak_players WHERE chat_id = ?", (chat_id,))
            await self._sqlite_conn.commit()

    async def update_tiebreak_score(self, chat_id: int, user_id: int, score: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("UPDATE tiebreak_players SET score = $1 WHERE chat_id = $2 AND user_id = $3", score, chat_id, user_id)
        else:
            await self._sqlite_conn.execute(
                "UPDATE tiebreak_players SET score = ? WHERE chat_id = ? AND user_id = ?",
                (score, chat_id, user_id)
            )
            await self._sqlite_conn.commit()

    async def set_tiebreak_moved(self, chat_id: int, user_id: int, has_moved: bool):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("UPDATE tiebreak_players SET has_moved = $1 WHERE chat_id = $2 AND user_id = $3", has_moved, chat_id, user_id)
        else:
            await self._sqlite_conn.execute(
                "UPDATE tiebreak_players SET has_moved = ? WHERE chat_id = ? AND user_id = ?",
                (has_moved, chat_id, user_id)
            )
            await self._sqlite_conn.commit()

    async def reset_tiebreak_has_moved(self, chat_id: int):
        if self._use_postgres:
            async with self._pg_pool.acquire() as conn:
                await conn.execute("UPDATE tiebreak_players SET has_moved = FALSE WHERE chat_id = $1", chat_id)
        else:
            await self._sqlite_conn.execute("UPDATE tiebreak_players SET has_moved = FALSE WHERE chat_id = ?", (chat_id,))
            await self._sqlite_conn.commit()
