import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x]
DATABASE_PATH = os.getenv("DATABASE_PATH", "bot_database.db")
DATABASE_URL = os.getenv("DATABASE_URL", "")

DEFAULT_ROUNDS = 3
DEFAULT_PLACES = 3
MOVE_TIMER = 60

GAME_EMOJI = {
    "football": "⚽",
    "basketball": "🏀",
    "bowling": "🎳",
    "dice": "🎲"
}
