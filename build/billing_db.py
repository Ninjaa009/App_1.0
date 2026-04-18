import sqlite3
import os
from datetime import date, datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "dorm_billing.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS rooms (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT    NOT NULL UNIQUE,
            floor       INTEGER NOT NULL DEFAULT 1,
            rent_price  REAL    NOT NULL DEFAULT 3000,
            is_occupied INTEGER NOT NULL DEFAULT 0,
            tenant_name TEXT,
            tenant_phone TEXT,
            move_in_date TEXT
        );

        CREATE TABLE IF NOT EXISTS settings (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS bills (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id          INTEGER NOT NULL REFERENCES rooms(id),
            year             INTEGER NOT NULL,
            month            INTEGER NOT NULL,
            rent             REAL    NOT NULL DEFAULT 0,
            elec_prev        REAL    NOT NULL DEFAULT 0,
            elec_curr        REAL    NOT NULL DEFAULT 0,
            elec_units       REAL    GENERATED ALWAYS AS (MAX(elec_curr - elec_prev, 0)) VIRTUAL,
            elec_rate        REAL    NOT NULL DEFAULT 5,
            water_prev       REAL    NOT NULL DEFAULT 0,
            water_curr       REAL    NOT NULL DEFAULT 0,
            water_units      REAL    GENERATED ALWAYS AS (MAX(water_curr - water_prev, 0)) VIRTUAL,
            water_rate       REAL    NOT NULL DEFAULT 18,
            other_charges    REAL    NOT NULL DEFAULT 0,
            other_note       TEXT,
            total            REAL    NOT NULL DEFAULT 0,
            is_paid          INTEGER NOT NULL DEFAULT 0,
            paid_date        TEXT,
            due_date         TEXT,
            created_date     TEXT    NOT NULL DEFAULT (date('now')),
            UNIQUE(room_id, year, month)
        );
    """)

    # default settings
    defaults = [
        ("elec_rate", "5"),
        ("water_rate", "18"),
        ("default_rent", "3000"),
        ("dorm_name", "หอพักของฉัน"),
    ]
    for key, value in defaults:
        c.execute("INSERT OR IGNORE INTO settings VALUES (?, ?)", (key, value))

    conn.commit()
    conn.close()


# ─── Settings ────────────────────────────────────────────────────────────────

def get_setting(key: str) -> str:
    conn = get_conn()
    row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    conn.close()
    return row["value"] if row else ""


def set_setting(key: str, value: str):
    conn = get_conn()
    conn.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()


# ─── Rooms ────────────────────────────────────────────────────────────────────

def get_all_rooms():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM rooms ORDER BY floor, room_number").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_room(room_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM rooms WHERE id=?", (room_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def add_room(room_number, floor, rent_price):
    conn = get_conn()
    conn.execute(
        "INSERT INTO rooms (room_number, floor, rent_price) VALUES (?,?,?)",
        (room_number, floor, rent_price),
    )
    conn.commit()
    conn.close()


def update_room(room_id, room_number, floor, rent_price, is_occupied,
                tenant_name, tenant_phone, move_in_date):
    conn = get_conn()
    conn.execute(
        """UPDATE rooms SET room_number=?, floor=?, rent_price=?, is_occupied=?,
           tenant_name=?, tenant_phone=?, move_in_date=? WHERE id=?""",
        (room_number, floor, rent_price, is_occupied,
         tenant_name, tenant_phone, move_in_date, room_id),
    )
    conn.commit()
    conn.close()


def delete_room(room_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM bills WHERE room_id=?", (room_id,))
    conn.execute("DELETE FROM rooms WHERE id=?", (room_id,))
    conn.commit()
    conn.close()


def checkout_room(room_id: int):
    conn = get_conn()
    conn.execute(
        "UPDATE rooms SET is_occupied=0, tenant_name=NULL, tenant_phone=NULL, move_in_date=NULL WHERE id=?",
        (room_id,),
    )
    conn.commit()
    conn.close()


# ─── Bills ────────────────────────────────────────────────────────────────────

def get_bills_by_month(year: int, month: int):
    conn = get_conn()
    rows = conn.execute(
        """SELECT b.*, r.room_number, r.floor, r.tenant_name
           FROM bills b JOIN rooms r ON b.room_id = r.id
           WHERE b.year=? AND b.month=?
           ORDER BY r.floor, r.room_number""",
        (year, month),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_bills_by_room(room_id: int):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM bills WHERE room_id=? ORDER BY year DESC, month DESC",
        (room_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_bill(bill_id: int):
    conn = get_conn()
    row = conn.execute(
        """SELECT b.*, r.room_number, r.floor, r.tenant_name
           FROM bills b JOIN rooms r ON b.room_id = r.id WHERE b.id=?""",
        (bill_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_last_meter(room_id: int, year: int, month: int):
    """Return previous bill's current meter readings as starting point."""
    conn = get_conn()
    row = conn.execute(
        """SELECT elec_curr, water_curr FROM bills
           WHERE room_id=? AND (year < ? OR (year=? AND month < ?))
           ORDER BY year DESC, month DESC LIMIT 1""",
        (room_id, year, year, month),
    ).fetchone()
    conn.close()
    return (row["elec_curr"], row["water_curr"]) if row else (0, 0)


def save_bill(room_id, year, month, rent, elec_prev, elec_curr, elec_rate,
              water_prev, water_curr, water_rate, other_charges, other_note, due_date):
    elec_units = max(elec_curr - elec_prev, 0)
    water_units = max(water_curr - water_prev, 0)
    total = rent + elec_units * elec_rate + water_units * water_rate + other_charges
    conn = get_conn()
    conn.execute(
        """INSERT OR REPLACE INTO bills
           (room_id, year, month, rent, elec_prev, elec_curr, elec_rate,
            water_prev, water_curr, water_rate, other_charges, other_note,
            total, due_date)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (room_id, year, month, rent, elec_prev, elec_curr, elec_rate,
         water_prev, water_curr, water_rate, other_charges, other_note,
         total, due_date),
    )
    conn.commit()
    conn.close()


def mark_paid(bill_id: int, paid_date: str = None):
    if paid_date is None:
        paid_date = date.today().isoformat()
    conn = get_conn()
    conn.execute(
        "UPDATE bills SET is_paid=1, paid_date=? WHERE id=?",
        (paid_date, bill_id),
    )
    conn.commit()
    conn.close()


def mark_unpaid(bill_id: int):
    conn = get_conn()
    conn.execute(
        "UPDATE bills SET is_paid=0, paid_date=NULL WHERE id=?",
        (bill_id,),
    )
    conn.commit()
    conn.close()


def delete_bill(bill_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM bills WHERE id=?", (bill_id,))
    conn.commit()
    conn.close()


# ─── Summary ─────────────────────────────────────────────────────────────────

def monthly_summary(year: int, month: int):
    conn = get_conn()
    row = conn.execute(
        """SELECT COUNT(*) as total_bills,
                  SUM(total) as total_amount,
                  SUM(CASE WHEN is_paid=1 THEN total ELSE 0 END) as paid_amount,
                  SUM(CASE WHEN is_paid=0 THEN total ELSE 0 END) as unpaid_amount,
                  SUM(CASE WHEN is_paid=1 THEN 1 ELSE 0 END) as paid_count,
                  SUM(CASE WHEN is_paid=0 THEN 1 ELSE 0 END) as unpaid_count
           FROM bills WHERE year=? AND month=?""",
        (year, month),
    ).fetchone()
    conn.close()
    return dict(row) if row else {}


init_db()
