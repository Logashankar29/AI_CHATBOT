import sqlite3
from datetime import datetime
from pathlib import Path

DB_DIR = Path(__file__).parent / "database"
DB_PATH = DB_DIR / "student_assistant.db"

DEFAULT_FAQS = [
    ("Where is Kongu Engineering College located?",
     "Kongu Engineering College is located at Perundurai Railway Station Road, Thoppupalayam, Perundurai, Erode - 638060, Tamil Nadu.",
     "College Information"),

    ("What is the college office phone number?",
     "The administration and reception contact numbers are 04294-226555, 04294-226666 and 04294-226500.",
     "Contact"),

    ("How can I contact the admission office?",
     "For admission enquiries, call 04294-226515 or 04294-226517. Mobile: 9965277765 or 9443020583.",
     "Admissions"),

    ("Does KEC offer Artificial Intelligence and Data Science?",
     "Yes. B.Tech Artificial Intelligence and Data Science is one of the undergraduate programmes offered at KEC.",
     "Departments"),

    ("Does KEC have hostel facilities?",
     "Yes. KEC provides separate hostels for boys and girls. Refer to the official college website for accommodation details.",
     "Hostel"),

    ("Does KEC provide bus transport?",
     "Yes. KEC provides bus transport facilities covering Erode, Tirupur, Salem, Karur and nearby districts.",
     "Transport"),

    ("Where can I access the student portal?",
     "Visit the KEC services portal at https://kms.kongu.edu/ to find student-related services.",
     "Student Portal"),

    ("How can I contact the KEC help desk?",
     "Contact the KEC Help Desk at helpdesk@kongu.edu or 9488644390.",
     "Help Desk"),

    ("What facilities are available in KEC?",
     "KEC provides library, hostel, transport, sports, Wi-Fi, dispensary and other campus facilities.",
     "Facilities"),
]

def get_connection():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")

        conn.execute("""CREATE TABLE IF NOT EXISTS faqs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            category TEXT NOT NULL
        )""")

        # Safe migration for source tracking fields used by the Knowledge Manager.
        columns = {row[1] for row in conn.execute("PRAGMA table_info(faqs)").fetchall()}
        if "source_url" not in columns:
            conn.execute("ALTER TABLE faqs ADD COLUMN source_url TEXT DEFAULT ''")
        if "updated_at" not in columns:
            conn.execute("ALTER TABLE faqs ADD COLUMN updated_at TEXT DEFAULT ''")

        for question, answer, category in DEFAULT_FAQS:
            existing = conn.execute(
                "SELECT 1 FROM faqs WHERE question = ?",
                (question,)
            ).fetchone()

            if not existing:
                conn.execute(
                    "INSERT INTO faqs (question, answer, category) VALUES (?, ?, ?)",
                    (question, answer, category)
                )

        conn.execute(
            """UPDATE faqs SET answer = ?
               WHERE question = ? AND answer LIKE '%Add the verified phone number%'""",
            ("For the college office, call 04294-226555, 04294-226666 or 04294-226500.",
             "How can I contact the college office?")
        )


def save_message(role, content):
    with get_connection() as conn:
        conn.execute("INSERT INTO messages (role, content) VALUES (?, ?)", (role, content))

def get_recent_messages(limit=50):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT role, content, created_at FROM messages ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [dict(row) for row in reversed(rows)]

def clear_chat():
    with get_connection() as conn:
        conn.execute("DELETE FROM messages")

def get_faqs():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT question, answer, category, COALESCE(source_url,'') AS source_url FROM faqs ORDER BY id"
        ).fetchall()
    return [dict(row) for row in rows]


def get_all_faq_records():
    with get_connection() as conn:
        rows = conn.execute("SELECT id, question, answer, category, COALESCE(source_url,'') AS source_url, COALESCE(updated_at,'') AS updated_at FROM faqs ORDER BY category, question").fetchall()
    return [dict(row) for row in rows]


def save_faq_record(question, answer, category, source_url="", faq_id=None):
    with get_connection() as conn:
        if faq_id:
            conn.execute("UPDATE faqs SET question=?, answer=?, category=?, source_url=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (question, answer, category, source_url, faq_id))
        else:
            conn.execute("INSERT INTO faqs (question, answer, category, source_url, updated_at) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)", (question, answer, category, source_url))


def delete_faq_record(faq_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM faqs WHERE id=?", (faq_id,))
