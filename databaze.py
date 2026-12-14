import sqlite3
import hashlib
import secrets
import hmac
from pathlib import Path
from datetime import date


DB_PATH = Path(__file__).resolve().parent / "utulek.db"


class Databaze:
    def __init__(self):
        self.vytvor_tabulky()
        self.zajisti_admina()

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
                    role TEXT NOT NULL DEFAULT 'user',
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
                "age_unit": "TEXT DEFAULT 'Years'",
                "arrival_date": "TEXT",
                "adoption_status": "TEXT DEFAULT 'Waiting'",
                "vaccination_status": "TEXT DEFAULT 'Not Vaccinated'",
            }

            for name, definition in new_columns.items():
                if name not in columns:
                    conn.execute(
                        f"ALTER TABLE dogs ADD COLUMN {name} {definition}"
                    )

            # role u starších users
            user_cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(users)")
            }
            if "role" not in user_cols:
                conn.execute(
                    "ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'"
                )

            # doplnění arrival_date u starých záznamů
            conn.execute("""
                UPDATE dogs
                SET arrival_date = date(created_at)
                WHERE arrival_date IS NULL OR arrival_date = ''
            """)

            # zdravá zvířata bez statusu -> Waiting
            conn.execute("""
                UPDATE dogs
                SET adoption_status = 'Waiting'
                WHERE (adoption_status IS NULL OR adoption_status = '')
                  AND health_status = 'Healthy'
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS adoption_applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dog_id INTEGER NOT NULL,
                    user_id INTEGER,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    address TEXT NOT NULL,
                    reason TEXT,
                    status TEXT NOT NULL DEFAULT 'Waitlist',
                    admin_comment TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (dog_id) REFERENCES dogs(id) ON DELETE CASCADE,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS adoption_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dog_id INTEGER,
                    application_id INTEGER,
                    dog_name TEXT,
                    status TEXT NOT NULL,
                    note TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (dog_id) REFERENCES dogs(id) ON DELETE SET NULL,
                    FOREIGN KEY (application_id) REFERENCES adoption_applications(id) ON DELETE SET NULL
                )
            """)

    def zajisti_admina(self):
        """Předdefinovaný admin účet – credentials nejsou v GUI."""
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            b"admin123",
            salt.encode("utf-8"),
            300_000
        ).hex()

        with self.pripoj() as conn:
            row = conn.execute(
                "SELECT id FROM users WHERE username = ? COLLATE NOCASE",
                ("admin_demo",)
            ).fetchone()

            if row is None:
                conn.execute("""
                    INSERT INTO users
                    (username, password_hash, password_salt, role)
                    VALUES (?, ?, ?, ?)
                """, ("admin_demo", password_hash, salt, "admin"))
            else:
                # vždy reset hesla admina na admin123 + role admin
                conn.execute("""
                    UPDATE users
                    SET password_hash = ?,
                        password_salt = ?,
                        role = 'admin'
                    WHERE id = ?
                """, (password_hash, salt, row["id"]))



    # PRIHLASENI

    def vytvor_ucet(self, username, password, role="user"):
        username = username.strip()

        if not username:
            return False, "Username cannot be empty."

        if len(username) > 50:
            return False, "Username is too long."

        if len(password) < 4 or len(password) > 8:
            return False, "Password must contain 4–8 characters."

        if role not in ("user", "viewer"):
            role = "user"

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
                    (username, password_hash, password_salt, role)
                    VALUES (?, ?, ?, ?)
                """, (username, password_hash, salt, role))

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

    # ZVIRATA

    def seznam_psu(self):
        with self.pripoj() as conn:
            rows = conn.execute("""
                SELECT
                    id, name, type, gender, breed, age,
                    age_unit, health_status, description,
                    image_path, created_at, arrival_date,
                    adoption_status, vaccination_status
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
        image_path=None,
        arrival_date=None,
        adoption_status="Waiting",
        vaccination_status="Not Vaccinated",
    ):
        if not arrival_date:
            arrival_date = date.today().isoformat()

        # automatická eligibility podle health
        if health_status == "Under treatment":
            adoption_status = adoption_status or "Waiting"
        elif health_status == "Healthy" and not adoption_status:
            adoption_status = "Waiting"

        with self.pripoj() as conn:
            cursor = conn.execute("""
                INSERT INTO dogs (
                    name, type, gender, breed, age,
                    age_unit, health_status, description, image_path,
                    arrival_date, adoption_status, vaccination_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name, animal_type, gender, breed, age,
                age_unit, health_status, description, image_path,
                arrival_date, adoption_status, vaccination_status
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
        image_path=None,
        arrival_date=None,
        adoption_status=None,
        vaccination_status=None,
    ):
        with self.pripoj() as conn:
            current = conn.execute(
                "SELECT * FROM dogs WHERE id = ?", (dog_id,)
            ).fetchone()

            if current is None:
                return False

            if arrival_date is None:
                arrival_date = current["arrival_date"] or date.today().isoformat()

            if adoption_status is None:
                adoption_status = current["adoption_status"] or "Waiting"

            if vaccination_status is None:
                vaccination_status = current["vaccination_status"] or "Not Vaccinated"

            # health změna -> auto eligibility
            if health_status == "Under treatment":
                if adoption_status not in ("Completed", "Rejected", "In Progress", "Waitlist"):
                    adoption_status = "Waiting"
            elif health_status == "Healthy":
                if adoption_status in (None, "", "Waiting") or (
                    current["health_status"] == "Under treatment"
                    and adoption_status not in ("Completed", "Rejected", "In Progress", "Waitlist")
                ):
                    adoption_status = "Waiting"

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
                    image_path = ?,
                    arrival_date = ?,
                    adoption_status = ?,
                    vaccination_status = ?
                WHERE id = ?
            """, (
                name, animal_type, gender, breed, age,
                age_unit, health_status, description,
                image_path, arrival_date, adoption_status,
                vaccination_status, dog_id
            ))

            return cursor.rowcount > 0

    def nastav_adoption_status(self, dog_id, status):
        with self.pripoj() as conn:
            cursor = conn.execute("""
                UPDATE dogs SET adoption_status = ? WHERE id = ?
            """, (status, dog_id))
            return cursor.rowcount > 0

    def smaz_psa(self, dog_id):
        with self.pripoj() as conn:
            # historie – jméno si schováme
            dog = conn.execute(
                "SELECT name FROM dogs WHERE id = ?", (dog_id,)
            ).fetchone()

            if dog:
                conn.execute("""
                    UPDATE adoption_history
                    SET dog_name = COALESCE(dog_name, ?)
                    WHERE dog_id = ?
                """, (dog["name"], dog_id))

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

    # ADOPCE

    def pridej_zadost(
        self, dog_id, user_id, first_name, last_name,
        email, phone, address, reason
    ):
        with self.pripoj() as conn:
            cursor = conn.execute("""
                INSERT INTO adoption_applications (
                    dog_id, user_id, first_name, last_name,
                    email, phone, address, reason, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Waitlist')
            """, (
                dog_id, user_id, first_name, last_name,
                email, phone, address, reason
            ))
            app_id = cursor.lastrowid

            conn.execute("""
                UPDATE dogs SET adoption_status = 'Waitlist' WHERE id = ?
            """, (dog_id,))

            return app_id

    def seznam_zadosti(self, status=None, pending_only=False):
        with self.pripoj() as conn:
            sql = """
                SELECT a.*, d.name AS dog_name, d.image_path AS dog_image,
                       d.breed AS dog_breed, d.type AS dog_type
                FROM adoption_applications a
                LEFT JOIN dogs d ON d.id = a.dog_id
            """
            params = []

            if pending_only:
                sql += " WHERE a.status = 'Waitlist'"
            elif status:
                sql += " WHERE a.status = ?"
                params.append(status)

            sql += " ORDER BY a.created_at DESC"

            rows = conn.execute(sql, params).fetchall()

        return [dict(row) for row in rows]

    def ziskej_zadost(self, app_id):
        with self.pripoj() as conn:
            row = conn.execute("""
                SELECT a.*,
                       d.name AS dog_name,
                       d.image_path AS dog_image,
                       d.breed AS dog_breed,
                       d.type AS dog_type,
                       d.gender AS dog_gender,
                       d.age AS dog_age,
                       d.age_unit AS dog_age_unit,
                       d.health_status AS dog_health,
                       d.vaccination_status AS dog_vaccination,
                       d.adoption_status AS dog_adoption_status,
                       d.arrival_date AS dog_arrival,
                       d.description AS dog_description
                FROM adoption_applications a
                LEFT JOIN dogs d ON d.id = a.dog_id
                WHERE a.id = ?
            """, (app_id,)).fetchone()

        return dict(row) if row else None


    def schval_zadost(self, app_id, admin_comment=""):
        with self.pripoj() as conn:
            app = conn.execute(
                "SELECT * FROM adoption_applications WHERE id = ?",
                (app_id,)
            ).fetchone()

            if not app or app["status"] != "Waitlist":
                return False

            conn.execute("""
                UPDATE adoption_applications
                SET status = 'In Progress',
                    admin_comment = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (admin_comment, app_id))

            conn.execute("""
                UPDATE dogs SET adoption_status = 'In Progress'
                WHERE id = ?
            """, (app["dog_id"],))

            return True

    def zamitni_zadost(self, app_id, admin_comment=""):
        with self.pripoj() as conn:
            app = conn.execute(
                "SELECT * FROM adoption_applications WHERE id = ?",
                (app_id,)
            ).fetchone()

            if not app or app["status"] not in ("Waitlist", "In Progress"):
                return False

            conn.execute("""
                UPDATE adoption_applications
                SET status = 'Rejected',
                    admin_comment = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (admin_comment, app_id))

            # jiné aktivní žádosti na stejné zvíře?
            other = conn.execute("""
                SELECT id FROM adoption_applications
                WHERE dog_id = ? AND id != ?
                  AND status IN ('Waitlist', 'In Progress')
                LIMIT 1
            """, (app["dog_id"], app_id)).fetchone()

            if other:
                # necháme status podle jiné žádosti
                pass
            else:
                # zdravé zvíře zpět na Waiting
                dog = conn.execute(
                    "SELECT health_status FROM dogs WHERE id = ?",
                    (app["dog_id"],)
                ).fetchone()
                if dog and dog["health_status"] == "Healthy":
                    conn.execute("""
                        UPDATE dogs SET adoption_status = 'Waiting'
                        WHERE id = ?
                    """, (app["dog_id"],))
                else:
                    conn.execute("""
                        UPDATE dogs SET adoption_status = 'Rejected'
                        WHERE id = ?
                    """, (app["dog_id"],))

            return True

    def dokonci_adopci(self, app_id, admin_comment=""):
        with self.pripoj() as conn:
            app = conn.execute(
                "SELECT * FROM adoption_applications WHERE id = ?",
                (app_id,)
            ).fetchone()

            if not app or app["status"] != "In Progress":
                return False

            dog = conn.execute(
                "SELECT name FROM dogs WHERE id = ?",
                (app["dog_id"],)
            ).fetchone()

            conn.execute("""
                UPDATE adoption_applications
                SET status = 'Completed',
                    admin_comment = COALESCE(NULLIF(?, ''), admin_comment),
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (admin_comment, app_id))

            conn.execute("""
                UPDATE dogs SET adoption_status = 'Completed'
                WHERE id = ?
            """, (app["dog_id"],))

            # ostatní pending na stejném zvířeti zamítnout
            conn.execute("""
                UPDATE adoption_applications
                SET status = 'Rejected',
                    admin_comment = 'Closed – animal already adopted',
                    updated_at = CURRENT_TIMESTAMP
                WHERE dog_id = ? AND id != ?
                  AND status IN ('Waitlist', 'In Progress')
            """, (app["dog_id"], app_id))

            conn.execute("""
                INSERT INTO adoption_history
                (dog_id, application_id, dog_name, status, note)
                VALUES (?, ?, ?, 'Completed', ?)
            """, (
                app["dog_id"], app_id,
                dog["name"] if dog else None,
                admin_comment or "Adoption completed"
            ))

            return True

    def pocet_pending_zadosti(self):
        with self.pripoj() as conn:
            row = conn.execute("""
                SELECT COUNT(*) AS c FROM adoption_applications
                WHERE status = 'Waitlist'
            """).fetchone()
        return row["c"] if row else 0

    def statistiky(self):
        with self.pripoj() as conn:
            total = conn.execute("SELECT COUNT(*) AS c FROM dogs").fetchone()["c"]

            available = conn.execute("""
                SELECT COUNT(*) AS c FROM dogs
                WHERE health_status = 'Healthy'
                  AND adoption_status IN ('Waiting', 'Waitlist')
            """).fetchone()["c"]

            adopted = conn.execute("""
                SELECT COUNT(*) AS c FROM dogs
                WHERE adoption_status = 'Completed'
            """).fetchone()["c"]

            under_treatment = conn.execute("""
                SELECT COUNT(*) AS c FROM dogs
                WHERE health_status = 'Under treatment'
            """).fetchone()["c"]

            by_type = conn.execute("""
                SELECT COALESCE(type, 'Unknown') AS label, COUNT(*) AS c
                FROM dogs GROUP BY COALESCE(type, 'Unknown')
            """).fetchall()

            by_health = conn.execute("""
                SELECT COALESCE(health_status, 'Unknown') AS label, COUNT(*) AS c
                FROM dogs GROUP BY COALESCE(health_status, 'Unknown')
            """).fetchall()

            by_adoption = conn.execute("""
                SELECT COALESCE(adoption_status, 'Waiting') AS label, COUNT(*) AS c
                FROM dogs GROUP BY COALESCE(adoption_status, 'Waiting')
            """).fetchall()

            monthly = conn.execute("""
                SELECT strftime('%Y-%m', created_at) AS month, COUNT(*) AS c
                FROM adoption_applications
                WHERE status = 'Completed'
                GROUP BY strftime('%Y-%m', created_at)
                ORDER BY month
            """).fetchall()

            # fallback z historie
            if not monthly:
                monthly = conn.execute("""
                    SELECT strftime('%Y-%m', created_at) AS month, COUNT(*) AS c
                    FROM adoption_history
                    WHERE status = 'Completed'
                    GROUP BY strftime('%Y-%m', created_at)
                    ORDER BY month
                """).fetchall()

        return {
            "total": total,
            "available": available,
            "adopted": adopted,
            "under_treatment": under_treatment,
            "by_type": [dict(r) for r in by_type],
            "by_health": [dict(r) for r in by_health],
            "by_adoption": [dict(r) for r in by_adoption],
            "monthly": [dict(r) for r in monthly],
        }
    