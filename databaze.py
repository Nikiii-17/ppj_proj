
import sqlite3
import hashlib
import secrets
import hmac
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "utulek.db"


class Databaze:
    def __init__(self):
        self.vytvor_tabulky()

    def pripoj(self):
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def vytvor_tabulky(self):
        with self.pripoj() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                    password_hash TEXT NOT NULL,
                    password_salt TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS dogs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    breed TEXT,
                    age INTEGER,
                    description TEXT,
                    image_path TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Kontrola existujících sloupců
            columns = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(dogs)")
            }

            # Automatické doplnění nových sloupců
            new_columns = {
                "type": "TEXT DEFAULT 'Unknown'",
                "gender": "TEXT DEFAULT 'Unknown'",
                "health_status": "TEXT DEFAULT 'Unknown'",
                "age_unit": "TEXT DEFAULT 'Years'"
            }

            for name, definition in new_columns.items():
                if name not in columns:
                    conn.execute(
                        f"ALTER TABLE dogs ADD COLUMN {name} {definition}"
                    )

    # ======================================
    # USERS
    # ======================================

    def vytvor_ucet(self, username, password):
        username = username.strip()

        if not username:
            return False, "Username cannot be empty."

        if len(username) > 50:
            return False, "Username is too long."

        if len(password) < 4 or len(password) > 8:
            return False, "Password must contain 4–8 characters."

        salt = secrets.token_hex(16)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            300_000
        ).hex()

        try:
            with self.pripoj() as conn:
                conn.execute("""
                    INSERT INTO users
                    (username, password_hash, password_salt)
                    VALUES (?, ?, ?)
                """, (username, password_hash, salt))

            return True, "Account created successfully."

        except sqlite3.IntegrityError:
            return False, "This username is already taken."

    def over_ucet(self, username, password):
        with self.pripoj() as conn:
            user = conn.execute("""
                SELECT * FROM users
                WHERE username = ?
            """, (username.strip(),)).fetchone()

        if user is None:
            return None

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            user["password_salt"].encode("utf-8"),
            300_000
        ).hex()

        if hmac.compare_digest(password_hash, user["password_hash"]):
            return dict(user)

        return None

    def smaz_uzivatele(self, user_id):
        with self.pripoj() as conn:
            cursor = conn.execute(
                "DELETE FROM users WHERE id = ?",
                (user_id,)
            )

            return cursor.rowcount > 0

    # ======================================
    # ANIMALS
    # ======================================

    def seznam_psu(self):
        with self.pripoj() as conn:
            rows = conn.execute("""
                SELECT
                    id, name, type, gender, breed, age,
                    age_unit, health_status, description,
                    image_path, created_at
                FROM dogs
                ORDER BY id DESC
            """).fetchall()

        return [dict(row) for row in rows]

    def pridej_psa(
        self,
        name,
        animal_type="Unknown",
        gender="Unknown",
        breed="",
        age=None,
        age_unit="Years",
        health_status="Unknown",
        description="",
        image_path=None
    ):
        with self.pripoj() as conn:
            cursor = conn.execute("""
                INSERT INTO dogs (
                    name, type, gender, breed, age,
                    age_unit, health_status, description, image_path
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name, animal_type, gender, breed, age,
                age_unit, health_status, description, image_path
            ))

            return cursor.lastrowid

    def uprav_psa(
        self,
        dog_id,
        name,
        animal_type="Unknown",
        gender="Unknown",
        breed="",
        age=None,
        age_unit="Years",
        health_status="Unknown",
        description="",
        image_path=None
    ):
        with self.pripoj() as conn:
            cursor = conn.execute("""
                UPDATE dogs
                SET
                    name = ?,
                    type = ?,
                    gender = ?,
                    breed = ?,
                    age = ?,
                    age_unit = ?,
                    health_status = ?,
                    description = ?,
                    image_path = ?
                WHERE id = ?
            """, (
                name, animal_type, gender, breed, age,
                age_unit, health_status, description,
                image_path, dog_id
            ))

            return cursor.rowcount > 0

    def smaz_psa(self, dog_id):
        with self.pripoj() as conn:

            # Smazání vybraného zvířete
            cursor = conn.execute(
                "DELETE FROM dogs WHERE id = ?",
                (dog_id,)
            )

            if cursor.rowcount == 0:
                return False

            # Načtení zbývajících zvířat
            animals = conn.execute("""
                SELECT id
                FROM dogs
                ORDER BY id ASC
            """).fetchall()

            # Dočasné záporné ID kvůli kolizím
            for animal in animals:
                old_id = animal["id"]

                conn.execute("""
                    UPDATE dogs
                    SET id = ?
                    WHERE id = ?
                """, (-old_id, old_id))

            # Přečíslování od 1
            for new_id, animal in enumerate(animals, start=1):
                old_id = animal["id"]

                conn.execute("""
                    UPDATE dogs
                    SET id = ?
                    WHERE id = ?
                """, (new_id, -old_id))

            # Reset automatického číslování SQLite
            conn.execute("""
                DELETE FROM sqlite_sequence
                WHERE name = 'dogs'
            """)

            if animals:
                conn.execute("""
                    INSERT INTO sqlite_sequence (name, seq)
                    VALUES ('dogs', ?)
                """, (len(animals),))

            return True
