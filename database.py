
import sqlite3
from datetime import datetime

DB_NAME = "inventory.db"


# 1. DATABASE CONNECTION AND TABLE CREATION

def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            supplier TEXT,
            quantity INTEGER NOT NULL DEFAULT 0,
            purchase_price REAL NOT NULL,
            selling_price REAL NOT NULL,
            low_stock INTEGER NOT NULL DEFAULT 5,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS stock_movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            movement_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            note TEXT,
            movement_date TEXT NOT NULL,
            FOREIGN KEY (product_id)
                REFERENCES products(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    return conn


# 2. ADD PRODUCT

def add_product(name, category, supplier, quantity,
                purchase_price, selling_price, low_stock):

    conn = connect_db()

    try:
        cursor = conn.execute("""
            INSERT INTO products
            (name, category, supplier, quantity,
             purchase_price, selling_price, low_stock, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, category, supplier, quantity,
            purchase_price, selling_price, low_stock,
            datetime.now().strftime("%Y-%m-%d")
        ))

        product_id = cursor.lastrowid

        if quantity > 0:
            conn.execute("""
                INSERT INTO stock_movements
                (product_id, movement_type, quantity, note, movement_date)
                VALUES (?, 'IN', ?, 'Initial Stock', ?)
            """, (
                product_id,
                quantity,
                datetime.now().strftime("%Y-%m-%d")
            ))

        conn.commit()
        return product_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 3. GET ALL PRODUCTS

def get_products(search="", category="All"):

    conn = connect_db()

    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if search:
        query += """
            AND (
                name LIKE ?
                OR category LIKE ?
                OR supplier LIKE ?
            )
        """
        keyword = f"%{search}%"
        params.extend([keyword, keyword, keyword])

    if category != "All":
        query += " AND category=?"
        params.append(category)

    query += " ORDER BY id DESC"

    rows = conn.execute(query, params).fetchall()
    conn.close()

    return rows


# 4. GET SINGLE PRODUCT

def get_product(product_id):

    conn = connect_db()

    row = conn.execute(
        "SELECT * FROM products WHERE id=?",
        (product_id,)
    ).fetchone()

    conn.close()
    return row


# 5. UPDATE PRODUCT DETAILS

def update_product(product_id, name, category, supplier,
                   purchase_price, selling_price, low_stock):

    conn = connect_db()

    cursor = conn.execute("""
        UPDATE products
        SET name=?, category=?, supplier=?,
            purchase_price=?, selling_price=?, low_stock=?
        WHERE id=?
    """, (
        name, category, supplier,
        purchase_price, selling_price, low_stock,
        product_id
    ))

    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()

    return updated


# 6. DELETE PRODUCT

def delete_product(product_id):

    conn = connect_db()

    cursor = conn.execute(
        "DELETE FROM products WHERE id=?",
        (product_id,)
    )

    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()

    return deleted


# 7. STOCK IN / STOCK OUT

def update_stock(product_id, movement_type, quantity, note=""):

    if movement_type not in ("IN", "OUT"):
        raise ValueError("Movement type must be IN or OUT")

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    conn = connect_db()

    try:
        conn.execute("BEGIN")

        product = conn.execute(
            "SELECT quantity FROM products WHERE id=?",
            (product_id,)
        ).fetchone()

        if product is None:
            raise ValueError("Product not found")

        current_quantity = product[0]

        if movement_type == "OUT" and quantity > current_quantity:
            raise ValueError("Not enough stock available")

        if movement_type == "IN":
            new_quantity = current_quantity + quantity
        else:
            new_quantity = current_quantity - quantity

        conn.execute(
            "UPDATE products SET quantity=? WHERE id=?",
            (new_quantity, product_id)
        )

        conn.execute("""
            INSERT INTO stock_movements
            (product_id, movement_type, quantity, note, movement_date)
            VALUES (?, ?, ?, ?, ?)
        """, (
            product_id,
            movement_type,
            quantity,
            note,
            datetime.now().strftime("%Y-%m-%d")
        ))

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 8. TOTAL PRODUCTS

def get_total_products():

    conn = connect_db()

    total = conn.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    conn.close()
    return total


# 9. TOTAL STOCK QUANTITY

def get_total_stock():

    conn = connect_db()

    total = conn.execute(
        "SELECT COALESCE(SUM(quantity), 0) FROM products"
    ).fetchone()[0]

    conn.close()
    return total


# 10. LOW STOCK PRODUCTS

def get_low_stock_products():

    conn = connect_db()

    rows = conn.execute("""
        SELECT * FROM products
        WHERE quantity > 0 AND quantity <= low_stock
        ORDER BY quantity ASC
    """).fetchall()

    conn.close()
    return rows


# 11. OUT OF STOCK PRODUCTS

def get_out_of_stock():

    conn = connect_db()

    rows = conn.execute("""
        SELECT * FROM products
        WHERE quantity = 0
    """).fetchall()

    conn.close()
    return rows


# 12. TOTAL INVENTORY VALUE

def get_inventory_value():

    conn = connect_db()

    total = conn.execute("""
        SELECT COALESCE(SUM(quantity * purchase_price), 0)
        FROM products
    """).fetchone()[0]

    conn.close()
    return total


# 13. CATEGORY-WISE STOCK

def get_category_totals():

    conn = connect_db()

    rows = conn.execute("""
        SELECT category, SUM(quantity)
        FROM products
        GROUP BY category
        ORDER BY category
    """).fetchall()

    conn.close()
    return rows


# 14. MONTHLY STOCK MOVEMENTS

def get_monthly_movements():

    conn = connect_db()

    rows = conn.execute("""
        SELECT
            substr(movement_date, 1, 7) AS month,
            SUM(CASE WHEN movement_type='IN'
                THEN quantity ELSE 0 END) AS stock_in,
            SUM(CASE WHEN movement_type='OUT'
                THEN quantity ELSE 0 END) AS stock_out
        FROM stock_movements
        GROUP BY month
        ORDER BY month
    """).fetchall()

    conn.close()
    return rows


# 15. RECENT STOCK MOVEMENTS

def get_recent_movements(limit=10):

    conn = connect_db()

    rows = conn.execute("""
        SELECT
            sm.id,
            p.name,
            sm.movement_type,
            sm.quantity,
            sm.note,
            sm.movement_date
        FROM stock_movements sm
        JOIN products p ON sm.product_id = p.id
        ORDER BY sm.id DESC
        LIMIT ?
    """, (limit,)).fetchall()

    conn.close()
    return rows


# 16. STOCK MOVEMENT HISTORY

def get_stock_history(product_id=None):

    conn = connect_db()

    query = """
        SELECT sm.id, p.name, sm.movement_type,
               sm.quantity, sm.note, sm.movement_date
        FROM stock_movements sm
        JOIN products p ON sm.product_id = p.id
    """

    params = []

    if product_id is not None:
        query += " WHERE sm.product_id=?"
        params.append(product_id)

    query += " ORDER BY sm.id DESC"

    rows = conn.execute(query, params).fetchall()
    conn.close()

    return rows


# 17. CATEGORY LIST

def get_categories():

    conn = connect_db()

    rows = conn.execute("""
        SELECT DISTINCT category
        FROM products
        ORDER BY category
    """).fetchall()

    conn.close()

    return [row[0] for row in rows]


# 18. MONTHLY REPORT

def get_monthly_report(month):

    conn = connect_db()

    rows = conn.execute("""
        SELECT
            movement_type,
            SUM(quantity),
            COUNT(*)
        FROM stock_movements
        WHERE substr(movement_date, 1, 7)=?
        GROUP BY movement_type
    """, (month,)).fetchall()

    conn.close()
    return rows


# 19. AVAILABLE MONTHS

def get_available_months():

    conn = connect_db()

    rows = conn.execute("""
        SELECT DISTINCT substr(movement_date, 1, 7)
        FROM stock_movements
        ORDER BY substr(movement_date, 1, 7) DESC
    """).fetchall()

    conn.close()

    return [row[0] for row in rows]
