from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from db import Database

def main_menu_keyboard():
    """Main menu keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎯 Test boshlash"), KeyboardButton(text="📚 Fanlar")],
            [KeyboardButton(text="📊 Natijalarim"), KeyboardButton(text="ℹ️ Yordam")]
        ],
        resize_keyboard=True
    )
    return keyboard

def subjects_keyboard(subjects):
    """Inline keyboard for subjects"""
    builder = InlineKeyboardBuilder()
    for subject in subjects:
        builder.button(
            text=subject[1],  # name
            callback_data=f"subject_{subject[0]}"  # id
        )
    builder.adjust(2)
    return builder.as_markup()

def question_choices_keyboard(choices, test_id, question_id):
    """Inline keyboard for question choices"""
    builder = InlineKeyboardBuilder()
    for choice in choices:
        builder.button(
            text=choice[2],  # choice text
            callback_data=f"answer_{test_id}_{question_id}_{choice[0]}"  # choice_id
        )
    builder.adjust(2)
    return builder.as_markup()

def admin_keyboard():
    """Admin menu keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="/add_subject"), KeyboardButton(text="/list_subjects")],
            [KeyboardButton(text="/add_question"), KeyboardButton(text="/list_questions")],
            [KeyboardButton(text="/stats"), KeyboardButton(text="/cancel")]
        ],
        resize_keyboard=True
    )
    return keyboard

def test_actions_keyboard():
    """Keyboard for test actions"""
    builder = InlineKeyboardBuilder()
    builder.button(text="🔄 Qayta boshlash", callback_data="restart_test")
    builder.button(text="📊 Boshqa test", callback_data="another_test")
    builder.button(text="🏠 Bosh menyu", callback_data="main_menu")
    builder.adjust(1)
    return builder.as_markup()

