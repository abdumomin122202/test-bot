from typing import List, Tuple
from config import GRADING_SYSTEM

def calculate_grade(percentage: float) -> str:
    """Calculate grade based on percentage"""
    if percentage >= GRADING_SYSTEM['A']:
        return 'A'
    elif percentage >= GRADING_SYSTEM['B']:
        return 'B'
    elif percentage >= GRADING_SYSTEM['C']:
        return 'C'
    else:
        return 'D'

def format_test_results(test_answers: List[Tuple], total_questions: int, correct_answers: int) -> str:
    """Format test results with wrong answers"""
    percentage = (correct_answers / total_questions) * 100
    grade = calculate_grade(percentage)
    
    result_text = (
        f"📊 Test natijalari:\n\n"
        f"✅ To'g'ri javoblar: {correct_answers}/{total_questions}\n"
        f"📈 Foiz: {percentage:.1f}%\n"
        f"🎓 Baho: {grade}\n\n"
    )
    
    # Add wrong answers
    wrong_answers = [ans for ans in test_answers if not ans[2]]  # is_correct = False
    if wrong_answers:
        result_text += "❌ Xatoliklar:\n"
        for i, answer in enumerate(wrong_answers, 1):
            question_text = answer[3][:50] + "..." if len(answer[3]) > 50 else answer[3]
            user_answer = answer[4] if answer[4] else "Javob berilmagan"
            result_text += f"{i}. {question_text}\n"
    
    return result_text

def validate_admin(user_id: int, admin_ids: List[int]) -> bool:
    """Check if user is admin"""
    return user_id in admin_ids