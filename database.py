
import sqlite3
import hashlib
import secrets
from pathlib import Path

DB_NAME = Path(__file__).parent / "thinkbetter.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        600000
    ).hex()

    return f"{salt}:{password_hash}"


def initialize_database():

    conn = get_connection()
    cursor = conn.cursor()

    # Table 1: Users
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
                CHECK(role IN ('coach', 'learner'))
        )
    """)

    # Table 2: Coaching frameworks
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS coaching_frameworks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            coach_id INTEGER NOT NULL,
            learner_id INTEGER NOT NULL,
            objective TEXT NOT NULL,
            principles TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (coach_id) REFERENCES users(id),
            FOREIGN KEY (learner_id) REFERENCES users(id)
        )
    """)

    # Table 3: Coaching sessions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id INTEGER NOT NULL,
            framework_id INTEGER NOT NULL,
            problem TEXT NOT NULL,
            baseline_score REAL,
            final_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (learner_id) REFERENCES users(id),
            FOREIGN KEY (framework_id)
                REFERENCES coaching_frameworks(id)
        )
    """)

    # Table 4: AI conversation messages
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            role TEXT NOT NULL
                CHECK(role IN ('user', 'assistant')),
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    """)

    # Create two demo accounts
    demo_users = [
        ("coach", "coach123", "coach"),
        ("learner", "learner123", "learner")
    ]

    for username, password, role in demo_users:

        cursor.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        )

        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO users
                (username, password_hash, role)
                VALUES (?, ?, ?)
            """, (username, hash_password(password), role))

    conn.commit()
    conn.close()

    print("Database initialized successfully!")


def authenticate_user(username, password):

    conn = get_connection()

    user = conn.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    ).fetchone()

    conn.close()

    if user is None:
        return None

    stored_hash = user["password_hash"]
    salt = stored_hash.split(":")[0]

    entered_hash = hash_password(password, salt)

    if secrets.compare_digest(entered_hash, stored_hash):
        return {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"]
        }

    return None

def get_learners():

    conn = get_connection()

    learners = conn.execute("""
        SELECT id, username
        FROM users
        WHERE role = 'learner'
        ORDER BY username
    """).fetchall()

    conn.close()

    return [dict(learner) for learner in learners]


def save_framework(coach_id, learner_id, objective, principles):

    conn = get_connection()

    try:
        coach = conn.execute(
            "SELECT role FROM users WHERE id = ?",
            (coach_id,)
        ).fetchone()

        learner = conn.execute(
            "SELECT role FROM users WHERE id = ?",
            (learner_id,)
        ).fetchone()

        if not coach or coach["role"] != "coach":
            raise ValueError("Invalid coach account.")

        if not learner or learner["role"] != "learner":
            raise ValueError("Invalid learner account.")

        if not objective.strip() or not principles:
            raise ValueError("Objective and principles are required.")

        principles_text = "|".join(principles)

        cursor = conn.execute("""
            INSERT INTO coaching_frameworks
            (coach_id, learner_id, objective, principles)
            VALUES (?, ?, ?, ?)
        """, (
            coach_id,
            learner_id,
            objective.strip(),
            principles_text
        ))

        conn.commit()

        return cursor.lastrowid

    finally:
        conn.close()


def get_active_framework(learner_id, coach_id=None):

    conn = get_connection()

    query = """
        SELECT *
        FROM coaching_frameworks
        WHERE learner_id = ?
    """

    params = [learner_id]

    if coach_id is not None:
        query += " AND coach_id = ?"
        params.append(coach_id)

    query += " ORDER BY id DESC LIMIT 1"

    framework = conn.execute(
        query, params
    ).fetchone()

    conn.close()

    if framework:
        result = dict(framework)
        result["principles"] = result["principles"].split("|")
        return result

    return None

def create_session(learner_id, framework_id, problem):

    conn = get_connection()

    try:
        framework = conn.execute("""
            SELECT id
            FROM coaching_frameworks
            WHERE id = ? AND learner_id = ?
        """, (framework_id, learner_id)).fetchone()

        if framework is None:
            raise ValueError("Invalid coaching framework.")

        if not problem.strip():
            raise ValueError("Problem cannot be empty.")

        cursor = conn.execute("""
            INSERT INTO sessions
            (learner_id, framework_id, problem)
            VALUES (?, ?, ?)
        """, (
            learner_id,
            framework_id,
            problem.strip()
        ))

        conn.commit()

        return cursor.lastrowid

    finally:
        conn.close()


def get_learner_sessions(learner_id):

    conn = get_connection()

    sessions = conn.execute("""
        SELECT *
        FROM sessions
        WHERE learner_id = ?
        ORDER BY id DESC
    """, (learner_id,)).fetchall()

    conn.close()

    return [dict(session) for session in sessions]


def get_session(session_id, learner_id):

    conn = get_connection()

    session = conn.execute("""
        SELECT *
        FROM sessions
        WHERE id = ? AND learner_id = ?
    """, (session_id, learner_id)).fetchone()

    conn.close()

    return dict(session) if session else None

def get_framework_by_id(framework_id, learner_id):
    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT *
            FROM coaching_frameworks
            WHERE id = ? AND learner_id = ?
            """,
            (framework_id, learner_id)
        ).fetchone()

        if row is None:
            return None

        framework = dict(row)
        framework["principles"] = (
            framework["principles"].split("|")
        )

        return framework

    finally:
        conn.close()


def save_message(session_id, learner_id, role, content):
    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role.")

    if not content.strip():
        raise ValueError("Message cannot be empty.")

    conn = get_connection()

    try:
        session = conn.execute(
            """
            SELECT id FROM sessions
            WHERE id = ? AND learner_id = ?
            """,
            (session_id, learner_id)
        ).fetchone()

        if session is None:
            raise ValueError("Invalid coaching session.")

        cursor = conn.execute(
            """
            INSERT INTO messages
            (session_id, role, content)
            VALUES (?, ?, ?)
            """,
            (session_id, role, content.strip())
        )

        conn.commit()

        return cursor.lastrowid

    finally:
        conn.close()


def get_session_messages(session_id, learner_id):
    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT m.id, m.role, m.content, m.created_at
            FROM messages m
            JOIN sessions s ON m.session_id = s.id
            WHERE m.session_id = ?
            AND s.learner_id = ?
            ORDER BY m.id ASC
            """,
            (session_id, learner_id)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()

def initialize_evaluations_table():

    conn = get_connection()

    try:

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL UNIQUE,
                final_reflection TEXT NOT NULL,
                baseline_details TEXT NOT NULL,
                final_details TEXT NOT NULL,
                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id)
                    REFERENCES sessions(id)
            )
            """
        )

        conn.commit()

    finally:
        conn.close()


def save_evaluation(
    session_id,
    learner_id,
    final_reflection,
    baseline,
    final
):

    import json

    conn = get_connection()

    try:

        session = conn.execute(
            """
            SELECT id, final_score
            FROM sessions
            WHERE id = ? AND learner_id = ?
            """,
            (session_id, learner_id)
        ).fetchone()

        if session is None:
            raise ValueError("Invalid session.")

        if session["final_score"] is not None:
            raise ValueError(
                "Session has already been completed."
            )

        conn.execute(
            """
            INSERT INTO evaluations (
                session_id,
                final_reflection,
                baseline_details,
                final_details
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                session_id,
                final_reflection,
                json.dumps(baseline),
                json.dumps(final)
            )
        )

        conn.execute(
            """
            UPDATE sessions
            SET baseline_score = ?,
                final_score = ?
            WHERE id = ? AND learner_id = ?
            """,
            (
                baseline["total_score"],
                final["total_score"],
                session_id,
                learner_id
            )
        )

        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:
        conn.close()


def get_evaluation(session_id, learner_id):

    import json

    conn = get_connection()

    try:

        row = conn.execute(
            """
            SELECT e.*
            FROM evaluations e
            JOIN sessions s
                ON e.session_id = s.id
            WHERE e.session_id = ?
            AND s.learner_id = ?
            """,
            (session_id, learner_id)
        ).fetchone()

        if row is None:
            return None

        result = dict(row)

        result["baseline_details"] = json.loads(
            result["baseline_details"]
        )

        result["final_details"] = json.loads(
            result["final_details"]
        )

        return result

    finally:
        conn.close()

def get_coach_learner_progress(
    coach_id,
    learner_id
):

    conn = get_connection()

    try:

        rows = conn.execute(
            """
            SELECT
                s.id AS session_id,
                s.framework_id,
                s.baseline_score,
                s.final_score,
                s.created_at

            FROM sessions s

            JOIN coaching_frameworks f
                ON s.framework_id = f.id

            WHERE f.coach_id = ?
                AND s.learner_id = ?
                AND f.learner_id = ?

            ORDER BY s.id ASC
            """,
            (
                coach_id,
                learner_id,
                learner_id
            )
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()

if __name__ == "__main__":
    initialize_database()
