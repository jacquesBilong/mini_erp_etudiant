# database.py
# -----------------
# SQLite helpers and CRUD functions for the Mini ERP Étudiant project.
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import List, Tuple, Any, Dict

DB_PATH = "mini_erp.db"

@contextmanager
def get_conn():
    """Context manager that yields a SQLite connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db() -> None:
    """Create tables if they don't exist."""
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                price REAL NOT NULL DEFAULT 0.0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                assignee TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

# -----------------
# Product operations
# -----------------

def add_product(name: str, category: str, quantity: int, price: float) -> int:
    now = datetime.utcnow().isoformat()
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO products (name, category, quantity, price, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name.strip(), category.strip(), int(quantity), float(price), now, now))
        return c.lastrowid

def update_stock(product_id: int, delta: int) -> None:
    """Increase/decrease stock by delta (can be negative)."""
    with get_conn() as conn:
        c = conn.cursor()
        # fetch current quantity
        row = c.execute("SELECT quantity FROM products WHERE id = ?", (product_id,)).fetchone()
        if not row:
            raise ValueError("Produit introuvable.")
        new_qte = int(row["quantity"]) + int(delta)
        if new_qte < 0:
            raise ValueError("Stock insuffisant pour cette sortie.")
        c.execute("""
            UPDATE products
            SET quantity = ?, updated_at = ?
            WHERE id = ?
        """, (new_qte, datetime.utcnow().isoformat(), product_id))

def list_products() -> List[sqlite3.Row]:
    with get_conn() as conn:
        c = conn.cursor()
        return c.execute("""
            SELECT id, name, category, quantity, price, created_at, updated_at
            FROM products
            ORDER BY id DESC
        """).fetchall()

# -----------------
# Task operations
# -----------------

def add_task(description: str, assignee: str, status: str = "À faire") -> int:
    now = datetime.utcnow().isoformat()
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO tasks (description, assignee, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (description.strip(), assignee.strip(), status.strip(), now, now))
        return c.lastrowid

def update_task_status(task_id: int, status: str) -> None:
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("""
            UPDATE tasks
            SET status = ?, updated_at = ?
            WHERE id = ?
        """, (status.strip(), datetime.utcnow().isoformat(), task_id))

def list_tasks() -> List[sqlite3.Row]:
    with get_conn() as conn:
        c = conn.cursor()
        return c.execute("""
            SELECT id, description, assignee, status, created_at, updated_at
            FROM tasks
            ORDER BY id DESC
        """).fetchall()

# -----------------
# Reporting
# -----------------

def generate_report(low_stock_threshold: int = 1) -> Dict[str, Any]:
    """Return a dictionary with summary figures for inventory and tasks."""
    with get_conn() as conn:
        c = conn.cursor()
        # Totals
        prod_rows = c.execute("SELECT quantity, price FROM products").fetchall()
        total_skus = c.execute("SELECT COUNT(*) AS n FROM products").fetchone()["n"]
        total_units = sum(int(r["quantity"]) for r in prod_rows)
        inventory_value = sum(float(r["quantity"]) * float(r["price"]) for r in prod_rows)

        # Low stock / out of stock
        low_stock = c.execute("""
            SELECT id, name, quantity FROM products
            WHERE quantity <= ?
            ORDER BY quantity ASC
        """, (low_stock_threshold,)).fetchall()

        # Tasks stats
        task_counts = dict(c.execute("""
            SELECT status, COUNT(*) as n FROM tasks GROUP BY status
        """).fetchall())

        pending_tasks = c.execute("""
            SELECT id, description, assignee, status FROM tasks
            WHERE status != 'Terminé'
            ORDER BY id DESC
            LIMIT 10
        """).fetchall()

        return {
            "total_skus": total_skus,
            "total_units": total_units,
            "inventory_value": round(inventory_value, 2),
            "low_stock": [dict(row) for row in low_stock],
            "task_counts": task_counts,
            "pending_tasks": [dict(row) for row in pending_tasks],
            "generated_at": datetime.utcnow().isoformat() + "Z"
        }
