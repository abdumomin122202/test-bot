from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List

@dataclass
class User:
    id: int
    tg_id: int
    username: Optional[str]
    first_name: str
    last_name: Optional[str]
    lang: str
    registered_at: datetime

@dataclass
class Subject:
    id: int
    name: str
    description: Optional[str]
    created_by: int
    created_at: datetime

@dataclass
class Question:
    id: int
    subject_id: int
    text: str
    explanation: Optional[str]
    created_by: int
    created_at: datetime
    image: Optional[str]
    choices: List['Choice'] = None

@dataclass
class Choice:
    id: int
    question_id: int
    text: str
    is_correct: bool

@dataclass
class Test:
    id: int
    user_id: int
    subject_id: int
    started_at: datetime
    finished_at: Optional[datetime]
    score: Optional[int]
    max_questions: int

@dataclass
class TestAnswer:
    id: int
    test_id: int
    question_id: int
    choice_id: Optional[int]
    is_correct: bool
    answered_at: datetime