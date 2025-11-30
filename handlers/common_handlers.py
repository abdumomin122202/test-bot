from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from db import Database
from keyboards import main_menu_keyboard

common_router = Router()

@common_router.message(Command("start"))
async def cmd_start(message: Message):
    db = Database()
    user = message.from_user
    
    # Register user if not exists
    db.add_user(
        tg_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )
    
    await message.answer(
        f"Salom, {user.first_name}! 🤖\n"
        f"Test botiga xush kelibsiz!\n\n"
        f"Quyidagi menyudan tanlang:",
        reply_markup=main_menu_keyboard()
    )

@common_router.message(Command("help"))
async def cmd_help(message: Message):
    help_text = (
        "🆘 Yordam\n\n"
        "🎯 Test boshlash - Fan tanlab test ishlash\n"
        "📚 Fanlar - Mavjud fanlar ro'yxati\n"
        "📊 Natijalarim - O'tgan testlar natijalari\n\n"
        "Admin bilan bog'lanish: @admin"
    )
    await message.answer(help_text)

@common_router.message(F.text == "ℹ️ Yordam")
async def help_message(message: Message):
    await cmd_help(message)