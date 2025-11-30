import sqlite3
import logging
from typing import List, Optional, Tuple
from datetime import datetime
from config import DB_PATH

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize database tables"""
        queries = [
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tg_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                lang TEXT DEFAULT 'uz',
                registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                explanation TEXT,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                image TEXT,
                FOREIGN KEY (subject_id) REFERENCES subjects (id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS choices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                is_correct BOOLEAN DEFAULT 0,
                FOREIGN KEY (question_id) REFERENCES questions (id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                finished_at TIMESTAMP,
                score INTEGER,
                max_questions INTEGER DEFAULT 30,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (subject_id) REFERENCES subjects (id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS test_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                choice_id INTEGER,
                is_correct BOOLEAN,
                answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (test_id) REFERENCES tests (id) ON DELETE CASCADE,
                FOREIGN KEY (question_id) REFERENCES questions (id),
                FOREIGN KEY (choice_id) REFERENCES choices (id)
            )
            """
        ]

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Enable WAL mode for better concurrent performance
            cursor.execute("PRAGMA journal_mode=WAL")
            for query in queries:
                cursor.execute(query)
            conn.commit()

    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)

    # User operations
    def add_user(self, tg_id: int, username: str, first_name: str, last_name: str, lang: str = 'uz') -> bool:
        """Add new user"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR IGNORE INTO users (tg_id, username, first_name, last_name, lang) VALUES (?, ?, ?, ?, ?)",
                    (tg_id, username, first_name, last_name, lang)
                )
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"Error adding user: {e}")
            return False

    def get_user(self, tg_id: int) -> Optional[Tuple]:
        """Get user by telegram ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
            return cursor.fetchone()

    # Subject operations
    def add_subject(self, name: str, description: str, created_by: int) -> int:
        """Add new subject"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO subjects (name, description, created_by) VALUES (?, ?, ?)",
                (name, description, created_by)
            )
            conn.commit()
            return cursor.lastrowid

    def get_subjects(self) -> List[Tuple]:
        """Get all subjects"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM subjects ORDER BY name")
            return cursor.fetchall()

    def get_subject(self, subject_id: int) -> Optional[Tuple]:
        """Get subject by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM subjects WHERE id = ?", (subject_id,))
            return cursor.fetchone()

    def delete_subject(self, subject_id: int) -> bool:
        """Delete subject"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"Error deleting subject: {e}")
            return False

    # Question operations
    def add_question(self, subject_id: int, text: str, explanation: str, created_by: int, image: str = None) -> int:
        """Add new question"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO questions (subject_id, text, explanation, created_by, image) VALUES (?, ?, ?, ?, ?)",
                (subject_id, text, explanation, created_by, image)
            )
            conn.commit()
            return cursor.lastrowid

    def add_choice(self, question_id: int, text: str, is_correct: bool) -> int:
        """Add choice for question"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO choices (question_id, text, is_correct) VALUES (?, ?, ?)",
                (question_id, text, is_correct)
            )
            conn.commit()
            return cursor.lastrowid

    def get_questions_by_subject(self, subject_id: int, limit: int = 30) -> List[Tuple]:
        """Get random questions for subject"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM questions WHERE subject_id = ? ORDER BY RANDOM() LIMIT ?",
                (subject_id, limit)
            )
            return cursor.fetchall()

    def get_question_choices(self, question_id: int) -> List[Tuple]:
        """Get choices for question"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM choices WHERE question_id = ? ORDER BY id",
                (question_id,)
            )
            return cursor.fetchall()

    def get_correct_choice(self, question_id: int) -> Optional[Tuple]:
        """Get correct choice for question"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM choices WHERE question_id = ? AND is_correct = 1",
                (question_id,)
            )
            return cursor.fetchone()

    # Test operations
    def start_test(self, user_id: int, subject_id: int, max_questions: int = 30) -> int:
        """Start new test session"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tests (user_id, subject_id, max_questions) VALUES (?, ?, ?)",
                (user_id, subject_id, max_questions)
            )
            conn.commit()
            return cursor.lastrowid

    def add_test_answer(self, test_id: int, question_id: int, choice_id: int, is_correct: bool) -> int:
        """Add test answer"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO test_answers (test_id, question_id, choice_id, is_correct) VALUES (?, ?, ?, ?)",
                (test_id, question_id, choice_id, is_correct)
            )
            conn.commit()
            return cursor.lastrowid

    def finish_test(self, test_id: int, score: int) -> bool:
        """Finish test session"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE tests SET finished_at = CURRENT_TIMESTAMP, score = ? WHERE id = ?",
                (score, test_id)
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_test_answers(self, test_id: int) -> List[Tuple]:
        """Get test answers with question and choice info"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ta.question_id, ta.choice_id, ta.is_correct, 
                       q.text as question_text, c.text as choice_text
                FROM test_answers ta
                JOIN questions q ON ta.question_id = q.id
                LEFT JOIN choices c ON ta.choice_id = c.id
                WHERE ta.test_id = ?
                ORDER BY ta.answered_at
            """, (test_id,))
            return cursor.fetchall()

    def get_active_test(self, user_id: int) -> Optional[Tuple]:
        """Get active test for user"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM tests WHERE user_id = ? AND finished_at IS NULL ORDER BY started_at DESC LIMIT 1",
                (user_id,)
            )
            return cursor.fetchone()