import aiosqlite
from datetime import date, timedelta
from config import DB_PATH


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS masters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                name TEXT NOT NULL,
                password TEXT NOT NULL,
                channel_id TEXT,
                bot_token TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                telegram_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (master_id) REFERENCES masters(id),
                UNIQUE(master_id, telegram_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                price INTEGER NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (master_id) REFERENCES masters(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS nail_lengths (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                price_addition INTEGER NOT NULL DEFAULT 0,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (master_id) REFERENCES masters(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS nail_shapes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                price_addition INTEGER NOT NULL DEFAULT 0,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (master_id) REFERENCES masters(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                is_available BOOLEAN DEFAULT 1,
                FOREIGN KEY (master_id) REFERENCES masters(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                service_id INTEGER NOT NULL,
                nail_length_id INTEGER,
                nail_shape_id INTEGER,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                phone TEXT NOT NULL,
                status TEXT DEFAULT 'confirmed',
                reminder_sent BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (master_id) REFERENCES masters(id),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (service_id) REFERENCES services(id),
                FOREIGN KEY (nail_length_id) REFERENCES nail_lengths(id),
                FOREIGN KEY (nail_shape_id) REFERENCES nail_shapes(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS design_photos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id INTEGER NOT NULL,
                file_id TEXT NOT NULL,
                FOREIGN KEY (appointment_id) REFERENCES appointments(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS portfolio (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                file_id TEXT NOT NULL,
                caption TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (master_id) REFERENCES masters(id)
            )
        """)
        await db.commit()


# --- Masters ---

async def register_master(telegram_id: int, name: str, password: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO masters (telegram_id, name, password) VALUES (?, ?, ?)",
            (telegram_id, name, password)
        )
        await db.commit()


async def get_master(telegram_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM masters WHERE telegram_id = ? AND is_active = 1",
            (telegram_id,)
        )
        return await cursor.fetchone()


async def get_master_by_id(master_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM masters WHERE id = ? AND is_active = 1",
            (master_id,)
        )
        return await cursor.fetchone()


async def verify_master(telegram_id: int, password: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM masters WHERE telegram_id = ? AND password = ? AND is_active = 1",
            (telegram_id, password)
        )
        return await cursor.fetchone()


async def update_master_token(master_id: int, bot_token: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE masters SET bot_token = ? WHERE id = ?",
            (bot_token, master_id)
        )
        await db.commit()


async def update_master_channel(master_id: int, channel_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE masters SET channel_id = ? WHERE id = ?",
            (channel_id, master_id)
        )
        await db.commit()


async def get_masters():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id, name FROM masters WHERE is_active = 1"
        )
        return await cursor.fetchall()


# --- Users ---

async def get_user(master_id: int, telegram_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM users WHERE master_id = ? AND telegram_id = ?",
            (master_id, telegram_id)
        )
        return await cursor.fetchone()


async def create_user(master_id: int, telegram_id: int, name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (master_id, telegram_id, name) VALUES (?, ?, ?)",
            (master_id, telegram_id, name)
        )
        await db.commit()


# --- Services ---

async def get_services(master_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM services WHERE master_id = ? AND is_active = 1",
            (master_id,)
        )
        return await cursor.fetchall()


async def get_service(service_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM services WHERE id = ?",
            (service_id,)
        )
        return await cursor.fetchone()


async def add_service(master_id: int, name: str, duration: int, price: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO services (master_id, name, duration_minutes, price) VALUES (?, ?, ?, ?)",
            (master_id, name, duration, price)
        )
        await db.commit()


async def update_service(service_id: int, name: str, duration: int, price: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE services SET name = ?, duration_minutes = ?, price = ? WHERE id = ?",
            (name, duration, price, service_id)
        )
        await db.commit()


async def delete_service(service_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE services SET is_active = 0 WHERE id = ?", (service_id,))
        await db.commit()


# --- Nail Lengths ---

async def get_nail_lengths(master_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM nail_lengths WHERE master_id = ? AND is_active = 1",
            (master_id,)
        )
        return await cursor.fetchall()


async def get_nail_length(length_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM nail_lengths WHERE id = ?",
            (length_id,)
        )
        return await cursor.fetchone()


async def add_nail_length(master_id: int, name: str, price_addition: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO nail_lengths (master_id, name, price_addition) VALUES (?, ?, ?)",
            (master_id, name, price_addition)
        )
        await db.commit()


async def update_nail_length(length_id: int, name: str, price_addition: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE nail_lengths SET name = ?, price_addition = ? WHERE id = ?",
            (name, price_addition, length_id)
        )
        await db.commit()


async def delete_nail_length(length_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE nail_lengths SET is_active = 0 WHERE id = ?", (length_id,))
        await db.commit()


# --- Nail Shapes ---

async def get_nail_shapes(master_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM nail_shapes WHERE master_id = ? AND is_active = 1",
            (master_id,)
        )
        return await cursor.fetchall()


async def get_nail_shape(shape_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM nail_shapes WHERE id = ?",
            (shape_id,)
        )
        return await cursor.fetchone()


async def add_nail_shape(master_id: int, name: str, price_addition: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO nail_shapes (master_id, name, price_addition) VALUES (?, ?, ?)",
            (master_id, name, price_addition)
        )
        await db.commit()


async def update_nail_shape(shape_id: int, name: str, price_addition: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE nail_shapes SET name = ?, price_addition = ? WHERE id = ?",
            (name, price_addition, shape_id)
        )
        await db.commit()


async def delete_nail_shape(shape_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE nail_shapes SET is_active = 0 WHERE id = ?", (shape_id,))
        await db.commit()


# --- Schedule ---

async def get_schedule(master_id: int, date_str: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM schedule WHERE master_id = ? AND date = ? AND is_available = 1",
            (master_id, date_str)
        )
        return await cursor.fetchall()


async def add_schedule(master_id: int, date_str: str, start_time: str, end_time: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO schedule (master_id, date, start_time, end_time) VALUES (?, ?, ?, ?)",
            (master_id, date_str, start_time, end_time)
        )
        await db.commit()


async def remove_schedule(schedule_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE schedule SET is_available = 0 WHERE id = ?", (schedule_id,))
        await db.commit()


async def get_available_dates(master_id: int):
    """Get all future dates that have schedule entries."""
    today = date.today().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT DISTINCT date FROM schedule WHERE master_id = ? AND date >= ? AND is_available = 1 ORDER BY date",
            (master_id, today)
        )
        rows = await cursor.fetchall()
        return [row[0] for row in rows]


# --- Available Slots ---

async def get_available_slots(master_id: int, date_str: str, service_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        service = await (await db.execute(
            "SELECT duration_minutes FROM services WHERE id = ?", (service_id,)
        )).fetchone()
        if not service:
            return []

        duration = service["duration_minutes"]

        schedule_slots = await (await db.execute(
            "SELECT start_time, end_time FROM schedule WHERE master_id = ? AND date = ? AND is_available = 1",
            (master_id, date_str)
        )).fetchall()

        existing = await (await db.execute(
            "SELECT time FROM appointments WHERE master_id = ? AND date = ? AND status != 'cancelled'",
            (master_id, date_str)
        )).fetchall()
        taken_times = {row["time"] for row in existing}

        available = []
        for slot in schedule_slots:
            start_h, start_m = map(int, slot["start_time"].split(":"))
            end_h, end_m = map(int, slot["end_time"].split(":"))

            current = start_h * 60 + start_m
            end_minutes = end_h * 60 + end_m

            while current + duration <= end_minutes:
                time_str = f"{current // 60:02d}:{current % 60:02d}"
                if time_str not in taken_times:
                    available.append(time_str)
                current += 30

        return available


# --- Appointments ---

async def create_appointment(master_id: int, user_id: int, service_id: int,
                             nail_length_id: int, nail_shape_id: int,
                             date_str: str, time_str: str, phone: str):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """INSERT INTO appointments
               (master_id, user_id, service_id, nail_length_id, nail_shape_id, date, time, phone)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (master_id, user_id, service_id, nail_length_id, nail_shape_id, date_str, time_str, phone)
        )
        await db.commit()
        return cursor.lastrowid


async def add_design_photo(appointment_id: int, file_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO design_photos (appointment_id, file_id) VALUES (?, ?)",
            (appointment_id, file_id)
        )
        await db.commit()


async def get_appointment_photos(appointment_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT file_id FROM design_photos WHERE appointment_id = ?",
            (appointment_id,)
        )
        return await cursor.fetchall()


async def get_appointment_by_id(appointment_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM appointments WHERE id = ?",
            (appointment_id,)
        )
        return await cursor.fetchone()


async def get_user_appointments(master_id: int, telegram_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT a.*, s.name as service_name, s.price as service_price,
                   nl.name as length_name, nl.price_addition as length_price,
                   ns.name as shape_name, ns.price_addition as shape_price
            FROM appointments a
            JOIN users u ON a.user_id = u.id
            JOIN services s ON a.service_id = s.id
            LEFT JOIN nail_lengths nl ON a.nail_length_id = nl.id
            LEFT JOIN nail_shapes ns ON a.nail_shape_id = ns.id
            WHERE a.master_id = ? AND u.telegram_id = ? AND a.status != 'cancelled'
            ORDER BY a.date, a.time
        """, (master_id, telegram_id))
        return await cursor.fetchall()


async def cancel_appointment(appointment_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE appointments SET status = 'cancelled' WHERE id = ?",
            (appointment_id,)
        )
        await db.commit()


async def get_upcoming_appointments(master_id: int):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT a.*, u.telegram_id, u.name as user_name, s.name as service_name
            FROM appointments a
            JOIN users u ON a.user_id = u.id
            JOIN services s ON a.service_id = s.id
            WHERE a.master_id = ? AND a.date = ? AND a.status = 'confirmed' AND a.reminder_sent = 0
        """, (master_id, tomorrow))
        return await cursor.fetchall()


async def get_master_upcoming_appointments(master_id: int):
    """Get appointments for tomorrow to notify the master."""
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT a.*, u.name as user_name, s.name as service_name
            FROM appointments a
            JOIN users u ON a.user_id = u.id
            JOIN services s ON a.service_id = s.id
            WHERE a.master_id = ? AND a.date = ? AND a.status = 'confirmed'
            ORDER BY a.time
        """, (master_id, tomorrow))
        return await cursor.fetchall()


async def get_today_appointments(master_id: int):
    today = date.today().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT a.*, u.name as user_name, s.name as service_name, s.price
            FROM appointments a
            JOIN users u ON a.user_id = u.id
            JOIN services s ON a.service_id = s.id
            WHERE a.master_id = ? AND a.date = ? AND a.status = 'confirmed'
            ORDER BY a.time
        """, (master_id, today))
        return await cursor.fetchall()


async def mark_reminder_sent(appointment_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE appointments SET reminder_sent = 1 WHERE id = ?",
            (appointment_id,)
        )
        await db.commit()


# --- Monthly Stats ---

async def get_monthly_stats(master_id: int, year: int, month: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        month_str = f"{year}-{month:02d}"
        cursor = await db.execute("""
            SELECT s.name, COUNT(*) as count,
                   SUM(s.price + COALESCE(nl.price_addition, 0) + COALESCE(ns.price_addition, 0)) as total
            FROM appointments a
            JOIN services s ON a.service_id = s.id
            LEFT JOIN nail_lengths nl ON a.nail_length_id = nl.id
            LEFT JOIN nail_shapes ns ON a.nail_shape_id = ns.id
            WHERE a.master_id = ? AND a.status = 'confirmed' AND a.date LIKE ?
            GROUP BY s.name
        """, (master_id, f"{month_str}%"))
        return await cursor.fetchall()


async def get_monthly_total(master_id: int, year: int, month: int):
    async with aiosqlite.connect(DB_PATH) as db:
        month_str = f"{year}-{month:02d}"
        cursor = await db.execute("""
            SELECT COUNT(*) as client_count,
                   SUM(s.price + COALESCE(nl.price_addition, 0) + COALESCE(ns.price_addition, 0)) as total
            FROM appointments a
            JOIN services s ON a.service_id = s.id
            LEFT JOIN nail_lengths nl ON a.nail_length_id = nl.id
            LEFT JOIN nail_shapes ns ON a.nail_shape_id = ns.id
            WHERE a.master_id = ? AND a.status = 'confirmed' AND a.date LIKE ?
        """, (master_id, f"{month_str}%"))
        return await cursor.fetchone()


async def get_monthly_appointments(master_id: int, year: int, month: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        month_str = f"{year}-{month:02d}"
        cursor = await db.execute("""
            SELECT a.*, u.name as user_name, u.telegram_id,
                   s.name as service_name, s.price as service_price,
                   nl.name as length_name, nl.price_addition as length_price,
                   ns.name as shape_name, ns.price_addition as shape_price
            FROM appointments a
            JOIN users u ON a.user_id = u.id
            JOIN services s ON a.service_id = s.id
            LEFT JOIN nail_lengths nl ON a.nail_length_id = nl.id
            LEFT JOIN nail_shapes ns ON a.nail_shape_id = ns.id
            WHERE a.master_id = ? AND a.status = 'confirmed' AND a.date LIKE ?
            ORDER BY a.date, a.time
        """, (master_id, f"{month_str}%"))
        return await cursor.fetchall()


# --- Portfolio ---

async def add_portfolio_photo(master_id: int, file_id: str, caption: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO portfolio (master_id, file_id, caption) VALUES (?, ?, ?)",
            (master_id, file_id, caption)
        )
        await db.commit()


async def get_portfolio_photos(master_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM portfolio WHERE master_id = ? ORDER BY created_at DESC",
            (master_id,)
        )
        return await cursor.fetchall()


async def delete_portfolio_photo(photo_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM portfolio WHERE id = ?", (photo_id,))
        await db.commit()
