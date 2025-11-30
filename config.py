import os
from dotenv import load_dotenv

load_dotenv()


BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = list(map(int, os.getenv("ADMIN_IDS", "").split(','))) if os.getenv("ADMIN_IDS") else []

# Database
DB_PATH = os.getenv("DB_PATH", "quiz_bot.db")

# Supported languages
LANGUAGES = {
    'uz': 'Uzbek',
    'ru': 'Russian', 
    'en': 'English'
}

# Grading system
GRADING_SYSTEM = {
    'A': 90,
    'B': 75,
    'C': 50,
    'D': 0
}