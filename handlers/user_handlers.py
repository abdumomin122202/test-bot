import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from db import Database
from keyboards import subjects_keyboard, question_choices_keyboard, main_menu_keyboard, test_actions_keyboard
from utils import format_test_results

logger = logging.getLogger(__name__)
user_router = Router()

class TestStates(StatesGroup):
    waiting_for_subject = State()
    in_test = State()

@user_router.message(F.text == "🎯 Test boshlash")
async def start_test_flow(message: Message, state: FSMContext):
    db = Database()
    subjects = db.get_subjects()
    
    if not subjects:
        await message.answer("❌ Hozircha hech qanday fan mavjud emas. Admin bilan bog'laning.")
        return
    
    await message.answer(
        "📚 Fan tanlang:",
        reply_markup=subjects_keyboard(subjects)
    )
    await state.set_state(TestStates.waiting_for_subject)

@user_router.callback_query(F.data.startswith("subject_"))
async def subject_selected(callback: CallbackQuery, state: FSMContext):
    subject_id = int(callback.data.split("_")[1])
    db = Database()
    
    # Get user ID from database
    user_data = db.get_user(callback.from_user.id)
    if not user_data:
        await callback.answer("❌ Ro'yxatdan o'tmagansiz. /start ni bosing.")
        return
    
    user_id = user_data[0]  # users table id
    
    # Start test session
    test_id = db.start_test(user_id, subject_id)
    
    # Get questions for the subject
    questions = db.get_questions_by_subject(subject_id)
    
    if not questions:
        await callback.message.edit_text("❌ Ushbu fanda hozircha savollar mavjud emas.")
        await state.clear()
        return
    
    # Store test data in state
    await state.update_data(
        test_id=test_id,
        subject_id=subject_id,
        questions=questions,
        current_question_index=0,
        correct_answers=0
    )
    
    # Show first question
    await show_question(callback.message, state)
    await state.set_state(TestStates.in_test)
    await callback.answer()

async def show_question(message: Message, state: FSMContext):
    data = await state.get_data()
    test_id = data['test_id']
    questions = data['questions']
    current_index = data['current_question_index']
    
    if current_index >= len(questions):
        # Test finished
        await finish_test(message, state)
        return
    
    question = questions[current_index]
    db = Database()
    choices = db.get_question_choices(question[0])  # question id
    
    # Format question text with progress
    progress = f"📊 Savol {current_index + 1}/{len(questions)}"
    question_text = f"{progress}\n\n❓ {question[2]}"  # question text
    
    keyboard = question_choices_keyboard(choices, test_id, question[0])
    
    if current_index == 0:
        await message.answer(question_text, reply_markup=keyboard)
    else:
        await message.edit_text(question_text, reply_markup=keyboard)

@user_router.callback_query(F.data.startswith("answer_"))
async def answer_selected(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    test_id = data['test_id']
    questions = data['questions']
    current_index = data['current_question_index']
    correct_answers = data['correct_answers']
    
    # Parse callback data: answer_testId_questionId_choiceId
    parts = callback.data.split('_')
    question_id = int(parts[2])
    choice_id = int(parts[3])
    
    db = Database()
    
    # Check if answer is correct
    correct_choice = db.get_correct_choice(question_id)
    is_correct = correct_choice and correct_choice[0] == choice_id
    
    # Save answer
    db.add_test_answer(test_id, question_id, choice_id, is_correct)
    
    # Update correct answers count
    if is_correct:
        correct_answers += 1
    
    # Move to next question
    current_index += 1
    await state.update_data(
        current_question_index=current_index,
        correct_answers=correct_answers
    )
    
    # Show next question or finish test
    await show_question(callback.message, state)
    await callback.answer()

async def finish_test(message: Message, state: FSMContext):
    data = await state.get_data()
    test_id = data['test_id']
    correct_answers = data['correct_answers']
    total_questions = len(data['questions'])
    
    db = Database()
    
    # Save test results
    db.finish_test(test_id, correct_answers)
    
    # Get test answers for detailed results
    test_answers = db.get_test_answers(test_id)
    
    # Format and send results
    results_text = format_test_results(test_answers, total_questions, correct_answers)
    
    await message.edit_text(
        results_text,
        reply_markup=test_actions_keyboard()
    )
    await state.clear()

@user_router.message(F.text == "📚 Fanlar")
async def list_subjects(message: Message):
    db = Database()
    subjects = db.get_subjects()
    
    if not subjects:
        await message.answer("❌ Hozircha hech qanday fan mavjud emas.")
        return
    
    subjects_text = "📚 Mavjud fanlar:\n\n"
    for subject in subjects:
        subjects_text += f"• {subject[1]}\n"  # subject name
        if subject[2]:  # description
            subjects_text += f"  📝 {subject[2]}\n"
        subjects_text += "\n"
    
    await message.answer(subjects_text)

@user_router.message(F.text == "📊 Natijalarim")
async def my_results(message: Message):
    db = Database()
    user_data = db.get_user(message.from_user.id)
    
    if not user_data:
        await message.answer("❌ Ro'yxatdan o'tmagansiz. /start ni bosing.")
        return
    
    # Get user's last test results
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.score, t.max_questions, t.finished_at, s.name 
            FROM tests t 
            JOIN subjects s ON t.subject_id = s.id 
            WHERE t.user_id = ? AND t.finished_at IS NOT NULL 
            ORDER BY t.finished_at DESC LIMIT 1
        """, (user_data[0],))
        test = cursor.fetchone()
    
    if not test:
        await message.answer("📝 Siz hali test ishlamagansiz.")
        return
    
    score, max_questions, finished_at, subject_name = test
    percentage = (score / max_questions) * 100
    
    from utils import calculate_grade
    grade = calculate_grade(percentage)
    
    result_text = (
        f"📊 Oxirgi test natijasi:\n\n"
        f"📚 Fan: {subject_name}\n"
        f"✅ To'g'ri javoblar: {score}/{max_questions}\n"
        f"📈 Foiz: {percentage:.1f}%\n"
        f"🎓 Baho: {grade}\n"
        f"⏰ Vaqt: {finished_at}"
    )
    
    await message.answer(result_text)

@user_router.callback_query(F.data == "restart_test")
async def restart_test(callback: CallbackQuery, state: FSMContext):
    await start_test_flow(callback.message, state)
    await callback.answer()

@user_router.callback_query(F.data == "another_test")
async def another_test(callback: CallbackQuery, state: FSMContext):
    await start_test_flow(callback.message, state)
    await callback.answer()

@user_router.callback_query(F.data == "main_menu")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "🏠 Bosh menyu:",
        reply_markup=main_menu_keyboard()
    )
    await callback.answer()