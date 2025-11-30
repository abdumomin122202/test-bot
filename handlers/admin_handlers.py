import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from db import Database
from keyboards import admin_keyboard
from config import ADMIN_IDS
from utils import validate_admin

logger = logging.getLogger(__name__)
admin_router = Router()

class AddQuestionStates(StatesGroup):
    waiting_for_subject = State()
    waiting_for_question = State()
    waiting_for_choices = State()
    waiting_for_correct = State()


class AddSubjectStates(StatesGroup):
    waiting_for_subject = State()

class RemoveSubjectStates(StatesGroup):
    waiting_for_subject = State()

@admin_router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not validate_admin(message.from_user.id, ADMIN_IDS):
        await message.answer("❌ Siz admin emassiz.")
        return
    
    await message.answer(
        "👨‍💼 Admin paneli:",
        reply_markup=admin_keyboard()
    )

@admin_router.message(Command("cancel"))
@admin_router.message(F.text == "/cancel")
async def cancel_handler(message: Message, state: FSMContext):
    if not validate_admin(message.from_user.id, ADMIN_IDS):
        return
    
    current_state = await state.get_state()
    if current_state is None:
        return
    
    await state.clear()
    await message.answer("❌ Amal bekor qilindi.", reply_markup=admin_keyboard())

# Subject management
@admin_router.message(Command("add_subject"))
async def add_subject_command(message: Message, state: FSMContext):
    if not validate_admin(message.from_user.id, ADMIN_IDS):
        return
    
    await message.answer(
        "Yangi fan qo'shish uchun quyidagi formatda yuboring:\n"
        "📝 Fan nomi | Tavsif (ixtiyoriy)\n\n"
        "Masalan: Matematika | Asosiy matematik amallar",
        reply_markup=admin_keyboard()
    )
    await state.set_state(AddSubjectStates.waiting_for_subject)

@admin_router.message(StateFilter(AddSubjectStates.waiting_for_subject))
async def process_subject(message: Message, state: FSMContext):
    try:
        parts = message.text.split('|', 1)
        name = parts[0].strip()
        description = parts[1].strip() if len(parts) > 1 else ""
        
        db = Database()
        subject_id = db.add_subject(name, description, message.from_user.id)
        
        await message.answer(f"✅ Fan muvaffaqiyatli qo'shildi! ID: {subject_id}")
        await state.clear()
        
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}\nQayta urinib ko'ring.")
        logger.error(f"Error adding subject: {e}")

@admin_router.message(Command("list_subjects"))
async def list_subjects_command(message: Message):
    if not validate_admin(message.from_user.id, ADMIN_IDS):
        return
    
    db = Database()
    subjects = db.get_subjects()
    
    if not subjects:
        await message.answer("❌ Hech qanday fan mavjud emas.")
        return
    
    subjects_text = "📚 Fanlar ro'yxati:\n\n"
    for subject in subjects:
        subjects_text += f"ID: {subject[0]}\nNomi: {subject[1]}\n"
        if subject[2]:
            subjects_text += f"Tavsif: {subject[2]}\n"
        subjects_text += f"Yaratilgan: {subject[4]}\n\n"
    
    await message.answer(subjects_text)

# Question management
@admin_router.message(Command("add_question"))
async def add_question_command(message: Message, state: FSMContext):
    if not validate_admin(message.from_user.id, ADMIN_IDS):
        return
    
    db = Database()
    subjects = db.get_subjects()
    
    if not subjects:
        await message.answer("❌ Avval fan qo'shing.")
        return
    
    subjects_text = "📚 Mavjud fanlar:\n"
    for subject in subjects:
        subjects_text += f"ID: {subject[0]} - {subject[1]}\n"
    
    await message.answer(
        f"{subjects_text}\n"
        "Savol qo'shish uchun fan ID sini kiriting:"
    )
    await state.set_state(AddQuestionStates.waiting_for_subject)

@admin_router.message(StateFilter(AddQuestionStates.waiting_for_subject))
async def process_question_subject(message: Message, state: FSMContext):
    try:
        subject_id = int(message.text)
        db = Database()
        subject = db.get_subject(subject_id)
        
        if not subject:
            await message.answer("❌ Bunday fan topilmadi. Qayta urinib ko'ring:")
            return
        
        await state.update_data(subject_id=subject_id)
        await message.answer(
            f"📚 Fan: {subject[1]}\n"
            "Endi savol matnini kiriting:"
        )
        await state.set_state(AddQuestionStates.waiting_for_question)
        
    except ValueError:
        await message.answer("❌ Fan ID raqam bo'lishi kerak. Qayta urinib ko'ring:")

@admin_router.message(StateFilter(AddQuestionStates.waiting_for_question))
async def process_question_text(message: Message, state: FSMContext):
    await state.update_data(question_text=message.text)
    await message.answer(
        "Endi variantlarni kiriting (4 ta variant, har biri yangi qatorda):\n"
        "Masalan:\n"
        "A) Javob 1\n"
        "B) Javob 2\n"
        "C) Javob 3\n"
        "D) Javob 4"
    )
    await state.set_state(AddQuestionStates.waiting_for_choices)

@admin_router.message(StateFilter(AddQuestionStates.waiting_for_choices))
async def process_question_choices(message: Message, state: FSMContext):
    try:
        choices = message.text.strip().split('\n')
        if len(choices) != 4:
            await message.answer("❌ Aynan 4 ta variant kiriting. Qayta urinib ko'ring:")
            return
        
        await state.update_data(choices=choices)
        await message.answer(
            "Endi to'g'ri javob variantini kiriting (A, B, C yoki D):"
        )
        await state.set_state(AddQuestionStates.waiting_for_correct)
        
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}\nQayta urinib ko'ring:")
        logger.error(f"Error processing choices: {e}")
        

@admin_router.message(StateFilter(AddQuestionStates.waiting_for_correct))
async def process_correct_answer(message: Message, state: FSMContext):
    try:
        correct_answer = message.text.strip().upper()
        if correct_answer not in ['A', 'B', 'C', 'D']:
            await message.answer("❌ A, B, C yoki D kiriting. Qayta urinib ko'ring:")
            return
        
        data = await state.get_data()
        subject_id = data['subject_id']
        question_text = data['question_text']
        choices = data['choices']
        
        db = Database()
        
        # Add question
        question_id = db.add_question(
            subject_id=subject_id,
            text=question_text,
            explanation="",
            created_by=message.from_user.id
        )
        
        # Add choices
        choice_letters = ['A', 'B', 'C', 'D']
        for i, choice_text in enumerate(choices):
            is_correct = (choice_letters[i] == correct_answer)
            db.add_choice(question_id, choice_text.strip(), is_correct)
        
        await message.answer(
            f"✅ Savol muvaffaqiyatli qo'shildi!\n"
            f"Savol ID: {question_id}\n"
            f"To'g'ri javob: {correct_answer}",
            reply_markup=admin_keyboard()
        )
        await state.clear()
        
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")
        logger.error(f"Error adding question: {e}")
        await state.clear()

@admin_router.message(Command("stats"))
async def stats_command(message: Message):
    if not validate_admin(message.from_user.id, ADMIN_IDS):
        return
    
    db = Database()
    
    with db.get_connection() as conn:
        cursor = conn.cursor()
        
        # User count
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        # Test count
        cursor.execute("SELECT COUNT(*) FROM tests WHERE finished_at IS NOT NULL")
        test_count = cursor.fetchone()[0]
        
        # Question count
        cursor.execute("SELECT COUNT(*) FROM questions")
        question_count = cursor.fetchone()[0]
        
        # Subject count
        cursor.execute("SELECT COUNT(*) FROM subjects")
        subject_count = cursor.fetchone()[0]
    
    stats_text = (
        "📊 Bot statistikasi:\n\n"
        f"👥 Foydalanuvchilar: {user_count}\n"
        f"📝 Testlar: {test_count}\n"
        f"❓ Savollar: {question_count}\n"
        f"📚 Fanlar: {subject_count}"
    )
    
    await message.answer(stats_text)