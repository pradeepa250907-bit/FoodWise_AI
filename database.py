
import sqlite3
from pathlib import Path

# Create database in the FoodWise_AI folder
DB_PATH = Path(__file__).resolve().parent / "foodwise.db"


def create_database():

    connection = sqlite3.connect(DB_PATH)

    # Enable foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    connection.executescript("""

    -- 1. USERS TABLE
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('student', 'admin', 'staff')),
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    -- 2. FOOD MENU TABLE
    CREATE TABLE IF NOT EXISTS menu_items (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT,
        price REAL NOT NULL CHECK(price >= 0),
        image_path TEXT,
        is_available INTEGER DEFAULT 1,
        max_daily_quantity INTEGER
    );

    -- 3. ORDERS TABLE
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number TEXT UNIQUE NOT NULL,
        student_id INTEGER NOT NULL,
        pickup_time TEXT,
        status TEXT DEFAULT 'Pending',
        payment_status TEXT DEFAULT 'Unpaid',
        total_amount REAL DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        billed_at TEXT,
        FOREIGN KEY(student_id) REFERENCES users(user_id)
    );

    -- 4. ORDER ITEMS TABLE
    CREATE TABLE IF NOT EXISTS order_items (
        order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        item_id INTEGER,
        item_name TEXT NOT NULL,
        unit_price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        line_total REAL NOT NULL,
        FOREIGN KEY(order_id) REFERENCES orders(order_id),
        FOREIGN KEY(item_id) REFERENCES menu_items(item_id)
    );

    -- 5. INVENTORY TABLE
    CREATE TABLE IF NOT EXISTS inventory_items (
        inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT NOT NULL,
        unit TEXT NOT NULL,
        quantity REAL DEFAULT 0,
        reorder_level REAL DEFAULT 0,
        unit_cost REAL DEFAULT 0,
        supplier_name TEXT,
        purchase_date TEXT,
        expiry_date TEXT
    );

    -- 6. RECIPE INGREDIENTS TABLE
    CREATE TABLE IF NOT EXISTS recipe_ingredients (
        recipe_id INTEGER PRIMARY KEY AUTOINCREMENT,
        menu_item_id INTEGER NOT NULL,
        inventory_id INTEGER NOT NULL,
        quantity_required REAL NOT NULL,
        FOREIGN KEY(menu_item_id) REFERENCES menu_items(item_id),
        FOREIGN KEY(inventory_id) REFERENCES inventory_items(inventory_id),
        UNIQUE(menu_item_id, inventory_id)
    );

    -- 7. STAFF TABLE
    CREATE TABLE IF NOT EXISTS staff (
        staff_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        staff_name TEXT NOT NULL,
        job_role TEXT,
        hourly_wage REAL DEFAULT 0,
        is_active INTEGER DEFAULT 1,
        FOREIGN KEY(user_id) REFERENCES users(user_id)
    );

    -- 8. STAFF ATTENDANCE TABLE
    CREATE TABLE IF NOT EXISTS attendance (
        attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
        staff_id INTEGER NOT NULL,
        attendance_date TEXT NOT NULL,
        check_in TEXT,
        check_out TEXT,
        hours_worked REAL DEFAULT 0,
        overtime_hours REAL DEFAULT 0,
        FOREIGN KEY(staff_id) REFERENCES staff(staff_id),
        UNIQUE(staff_id, attendance_date)
    );

    -- 9. EXPENSES TABLE
    CREATE TABLE IF NOT EXISTS expenses (
        expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        description TEXT,
        expense_date TEXT DEFAULT CURRENT_DATE
    );

    -- 10. FEEDBACK TABLE
    CREATE TABLE IF NOT EXISTS feedback (
        feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        rating INTEGER CHECK(rating BETWEEN 1 AND 5),
        comments TEXT,
        submitted_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(student_id) REFERENCES users(user_id)
    );

    """)

    connection.commit()

    # Display created tables
    cursor = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """)

    print("FOODWISE AI DATABASE CREATED SUCCESSFULLY!")
    print("-------------------------------------------")
    print("Database location:", DB_PATH)
    print("\nCreated tables:")

    for table in cursor.fetchall():
        print("-", table[0])

    connection.close()


if __name__ == "__main__":
    create_database()
