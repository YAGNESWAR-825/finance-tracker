# finance_database.py
import sqlite3
import os
from datetime import datetime

DEFAULT_DB = "finance_tracker.db"

class DatabaseManager:
    def __init__(self, db_path=None):
        self.db_path = db_path or DEFAULT_DB
        need_init = not os.path.exists(self.db_path)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        if need_init:
            self._create_tables()
        else:
            # Ensure schema is up-to-date (create any missing tables/columns)
            self._create_tables()

    def _create_tables(self):
        # Users
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )""")

        # Categories (user-specific optional)
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT NOT NULL,
            UNIQUE(user_id, name)
        )""")

        # Expenses
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            category TEXT,
            amount REAL NOT NULL,
            description TEXT
        )""")

        # Budgets (monthly budgets optionally per category)
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            month TEXT NOT NULL,        -- format YYYY-MM
            category TEXT,              -- NULL = overall monthly budget, otherwise per-category
            limit_amount REAL NOT NULL,
            spent_amount REAL DEFAULT 0,
            UNIQUE(user_id, month, category)
        )""")

        self.conn.commit()

    # Generic helpers
    def execute(self, sql, params=(), commit=False):
        cur = self.conn.execute(sql, params)
        if commit:
            self.conn.commit()
        return cur

    def fetchone(self, sql, params=()):
        cur = self.conn.execute(sql, params)
        return cur.fetchone()

    def fetchall(self, sql, params=()):
        cur = self.conn.execute(sql, params)
        return cur.fetchall()

    def close(self):
        self.conn.commit()
        self.conn.close()

    # --- Users ---
    def user_exists(self, username):
        row = self.fetchone("SELECT user_id FROM users WHERE username=?", (username,))
        return row is not None

    def add_user(self, username, password_hash):
        cur = self.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password_hash), commit=True)
        return cur.lastrowid

    def validate_user(self, username, password_hash):
        row = self.fetchone("SELECT user_id, username FROM users WHERE username=? AND password=?", (username, password_hash))
        return dict(row) if row else None

    def change_password(self, user_id, new_password_hash):
        self.execute("UPDATE users SET password=? WHERE user_id=?", (new_password_hash, user_id), commit=True)

    # --- Categories ---
    def add_category(self, user_id, name):
        try:
            self.execute("INSERT INTO categories (user_id, name) VALUES (?, ?)", (user_id, name), commit=True)
            return True
        except sqlite3.IntegrityError:
            return False

    def get_categories(self, user_id):
        rows = self.fetchall("SELECT id, name FROM categories WHERE user_id IS NULL OR user_id=? ORDER BY name", (user_id,))
        return [dict(r) for r in rows]

    # --- Expenses ---
    def add_expense(self, user_id, date_str, category, amount, description=""):
        self.execute("INSERT INTO expenses (user_id, date, category, amount, description) VALUES (?, ?, ?, ?, ?)",
                     (user_id, date_str, category, amount, description), commit=True)

    def update_expense(self, expense_id, user_id, date_str, category, amount, description):
        self.execute("UPDATE expenses SET date=?, category=?, amount=?, description=? WHERE id=? AND user_id=?",
                     (date_str, category, amount, description, expense_id, user_id), commit=True)

    def delete_expense(self, expense_id, user_id):
        self.execute("DELETE FROM expenses WHERE id=? AND user_id=?", (expense_id, user_id), commit=True)

    def fetch_expenses(self, user_id, start=None, end=None, category=None, search_text=None):
        sql = "SELECT id, date, category, amount, description FROM expenses WHERE user_id=?"
        params = [user_id]
        if start:
            sql += " AND date>=?"
            params.append(start)
        if end:
            sql += " AND date<=?"
            params.append(end)
        if category:
            sql += " AND category=?"
            params.append(category)
        if search_text:
            sql += " AND (description LIKE ? OR category LIKE ?)"
            like = f"%{search_text}%"
            params.extend([like, like])
        sql += " ORDER BY date DESC"
        rows = self.fetchall(sql, tuple(params))
        return [dict(r) for r in rows]

    def get_user_expense_totals_by_category(self, user_id, start=None, end=None):
        sql = "SELECT category, SUM(amount) AS total FROM expenses WHERE user_id=?"
        params = [user_id]
        if start:
            sql += " AND date>=?"
            params.append(start)
        if end:
            sql += " AND date<=?"
            params.append(end)
        sql += " GROUP BY category"
        rows = self.fetchall(sql, tuple(params))
        return {r["category"] or "Uncategorized": r["total"] for r in rows}

    # --- Budgets ---
    def set_budget(self, user_id, month, limit_amount, category=None):
        # upsert
        existing = self.fetchone("SELECT id FROM budgets WHERE user_id=? AND month=? AND category IS ?", (user_id, month, category))
        if existing:
            self.execute("UPDATE budgets SET limit_amount=? WHERE id=?", (limit_amount, existing["id"]), commit=True)
        else:
            self.execute("INSERT INTO budgets (user_id, month, category, limit_amount) VALUES (?, ?, ?, ?)",
                         (user_id, month, category, limit_amount), commit=True)

    def get_budget(self, user_id, month, category=None):
        row = self.fetchone("SELECT id, limit_amount, spent_amount FROM budgets WHERE user_id=? AND month=? AND category IS ?",
                            (user_id, month, category))
        return dict(row) if row else None

    def adjust_spent(self, user_id, month, delta_amount, category=None):
        b = self.get_budget(user_id, month, category)
        if b:
            new_spent = (b["spent_amount"] or 0) + delta_amount
            self.execute("UPDATE budgets SET spent_amount=? WHERE id=?", (new_spent, b["id"]), commit=True)

    # --- Export helpers ---
    def export_expenses_to_csv(self, user_id, filepath, start=None, end=None, category=None):
        import csv
        rows = self.fetch_expenses(user_id, start, end, category)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "date", "category", "amount", "description"])
            for r in rows:
                writer.writerow([r["id"], r["date"], r["category"], r["amount"], r["description"]])
        return len(rows)

    def export_expenses_to_excel(self, user_id, filepath, start=None, end=None, category=None):
        try:
            import pandas as pd
        except ImportError:
            raise RuntimeError("pandas required for Excel export")
        rows = self.fetch_expenses(user_id, start, end, category)
        df = pd.DataFrame(rows)
        df.to_excel(filepath, index=False)
        return len(rows)
