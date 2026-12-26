
import sqlite3
import pandas as pd

DB_NAME = "expenses.db"


def create_table():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS monthly_budgets (
            month TEXT PRIMARY KEY,
            amount REAL NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS category_budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            UNIQUE(month, category)
        )
    """)

    conn.commit()
    conn.close()


def add_expense(date, category, amount, description):
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO expenses (date, category, amount, description)
        VALUES (?, ?, ?, ?)
    """, (date, category, amount, description))

    conn.commit()
    conn.close()


def get_expenses():
    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query(
        "SELECT * FROM expenses ORDER BY date DESC, id DESC",
        conn
    )

    conn.close()
    return df


def delete_expense(expense_id):
    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    conn.commit()
    conn.close()


# MONTHLY BUDGET FUNCTIONS

def set_monthly_budget(month, amount):
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO monthly_budgets (month, amount)
        VALUES (?, ?)
        ON CONFLICT(month)
        DO UPDATE SET amount = excluded.amount
    """, (month, amount))

    conn.commit()
    conn.close()


def get_monthly_budget(month):
    conn = sqlite3.connect(DB_NAME)

    result = conn.execute(
        "SELECT amount FROM monthly_budgets WHERE month = ?",
        (month,)
    ).fetchone()

    conn.close()

    return result[0] if result else 0


# CATEGORY BUDGET FUNCTIONS

def set_category_budget(month, category, amount):
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO category_budgets (month, category, amount)
        VALUES (?, ?, ?)
        ON CONFLICT(month, category)
        DO UPDATE SET amount = excluded.amount
    """, (month, category, amount))

    conn.commit()
    conn.close()


def get_category_budgets(month):
    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query(
        """
        SELECT category, amount
        FROM category_budgets
        WHERE month = ?
        """,
        conn,
        params=(month,)
    )

    conn.close()
    return df
