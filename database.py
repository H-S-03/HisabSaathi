import sqlite3
import os
from pathlib import Path
from datetime import datetime, date

DB_PATH = Path(os.environ.get("HISABSAATHI_DB", Path(__file__).resolve().parent / "hisabsaathi.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT NOT NULL,
                item TEXT DEFAULT '',
                quantity REAL,
                amount REAL NOT NULL CHECK(amount > 0),
                type TEXT NOT NULL CHECK(type IN ('credit','cash','payment','expense')),
                note TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                reversed INTEGER NOT NULL DEFAULT 0
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_customer ON transactions(customer)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(created_at)")


def add_transaction(customer, item, quantity, amount, tx_type, note=""):
    now = datetime.now().isoformat(timespec="seconds")
    with connect() as conn:
        cursor = conn.execute(
            """INSERT INTO transactions
               (customer, item, quantity, amount, type, note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (customer, item, quantity, amount, tx_type, note, now),
        )
        transaction_id = cursor.lastrowid
    balance = calculate_customer_balance(customer)
    return {
        "transaction_id": transaction_id,
        "customer": customer,
        "amount": amount,
        "type": tx_type,
        "balance": balance,
        "created_at": now,
    }


def calculate_customer_balance(customer):
    with connect() as conn:
        row = conn.execute("""
            SELECT
              COALESCE(SUM(CASE WHEN type='credit' AND reversed=0 THEN amount ELSE 0 END),0)
              - COALESCE(SUM(CASE WHEN type='payment' AND reversed=0 THEN amount ELSE 0 END),0)
              AS balance
            FROM transactions
            WHERE LOWER(customer)=LOWER(?)
        """, (customer,)).fetchone()
    return round(float(row["balance"]), 2)


def get_transactions(limit=100):
    with connect() as conn:
        rows = conn.execute("""
            SELECT * FROM transactions
            ORDER BY id DESC LIMIT ?
        """, (limit,)).fetchall()
    return [dict(row) for row in rows]


def get_customer_ledger(customer):
    with connect() as conn:
        rows = conn.execute("""
            SELECT * FROM transactions
            WHERE LOWER(customer)=LOWER(?)
            ORDER BY id DESC
        """, (customer,)).fetchall()
    transactions = [dict(row) for row in rows]
    return {
        "customer": customer,
        "balance": calculate_customer_balance(customer),
        "transactions": transactions,
    }


def get_dashboard():
    today = date.today().isoformat()
    with connect() as conn:
        row = conn.execute("""
            SELECT
              COALESCE(SUM(CASE WHEN type='cash' AND reversed=0 THEN amount ELSE 0 END),0) AS cash_sales,
              COALESCE(SUM(CASE WHEN type='credit' AND reversed=0 THEN amount ELSE 0 END),0) AS credit_sales,
              COALESCE(SUM(CASE WHEN type='payment' AND reversed=0 THEN amount ELSE 0 END),0) AS payments_received,
              COALESCE(SUM(CASE WHEN type='expense' AND reversed=0 THEN amount ELSE 0 END),0) AS expenses
            FROM transactions
            WHERE substr(created_at,1,10)=?
        """, (today,)).fetchone()
        outstanding = conn.execute("""
            SELECT COALESCE(SUM(CASE WHEN type='credit' AND reversed=0 THEN amount
                                     WHEN type='payment' AND reversed=0 THEN -amount
                                     ELSE 0 END),0) AS total
            FROM transactions
        """).fetchone()
        count = conn.execute("""
            SELECT COUNT(*) AS total FROM transactions
            WHERE substr(created_at,1,10)=? AND reversed=0
        """, (today,)).fetchone()
    data = {key: round(float(row[key]), 2) for key in
            ["cash_sales", "credit_sales", "payments_received", "expenses"]}
    data["total_sales"] = round(data["cash_sales"] + data["credit_sales"], 2)
    data["outstanding"] = round(float(outstanding["total"]), 2)
    data["transaction_count"] = int(count["total"])
    data["date"] = today
    return data


def reverse_transaction(transaction_id):
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM transactions WHERE id=? AND reversed=0",
            (transaction_id,),
        ).fetchone()
        if row is None:
            return {"ok": False, "error": "Transaction not found or already reversed."}
        conn.execute("UPDATE transactions SET reversed=1 WHERE id=?", (transaction_id,))
    return {"ok": True, "message": "Transaction reversed. Original record retained for audit."}
