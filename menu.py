
import sqlite3
from database import DB_PATH

MENU_ITEMS = [
    # Breakfast
    ("Idli", "Breakfast", "Soft steamed idlis", 30, "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=500"),
    ("Dosa", "Breakfast", "Crispy South Indian dosa", 40, "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?w=500"),
    ("Bread Toast", "Breakfast", "Fresh toasted bread", 25, "https://images.unsplash.com/photo-1525351484163-7529414344d8?w=500"),
    ("Poori", "Breakfast", "Fluffy poori", 40, "https://images.unsplash.com/photo-1626777552726-4a6b54c97e46?w=500"),
    ("Vada", "Breakfast", "Crispy medu vada", 15, "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=500"),
    ("Tea", "Breakfast", "Hot refreshing tea", 12, "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?w=500"),
    ("Coffee", "Breakfast", "Fresh hot coffee", 15, "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=500"),
    ("Ragi Malt", "Breakfast", "Healthy ragi drink", 25, ""),
    ("Horlicks", "Breakfast", "Hot Horlicks", 25, ""),
    ("Boost", "Breakfast", "Energy drink", 25, ""),
    ("Badam Milk", "Breakfast", "Almond milk", 30, ""),
    ("Nuts Smoothie", "Breakfast", "Mixed nuts smoothie", 60, ""),
    ("Boiled Egg", "Breakfast", "Fresh boiled egg", 12, ""),
    ("Ada Dosa", "Breakfast", "Traditional ada dosa", 45, ""),
    ("Ven Pongal", "Breakfast", "Traditional ven pongal", 40, ""),
    ("Sweet Pongal", "Breakfast", "Traditional sweet pongal", 35, ""),

    # Snacks
    ("Roasted Peanuts", "Snacks", "Crunchy roasted peanuts", 20, ""),
    ("Channa", "Snacks", "Boiled channa", 20, ""),
    ("Bread Toast", "Snacks", "Crispy bread toast", 25, ""),
    ("Biscuits", "Snacks", "Tasty biscuits", 10, ""),
    ("Veg Puffs", "Snacks", "Vegetable-filled puff", 20, ""),
    ("Egg Puffs", "Snacks", "Egg-filled puff", 25, ""),
    ("Paneer Puffs", "Snacks", "Paneer-filled puff", 30, ""),
    ("Chicken Puffs", "Snacks", "Chicken-filled puff", 30, ""),
    ("Mushroom Puffs", "Snacks", "Mushroom-filled puff", 25, ""),
    ("Chicken Sandwich", "Snacks", "Fresh chicken sandwich", 60, ""),
    ("Egg Sandwich", "Snacks", "Fresh egg sandwich", 40, ""),
    ("Paneer Sandwich", "Snacks", "Paneer sandwich", 50, ""),
    ("Potato Chips", "Snacks", "Crispy potato chips", 20, ""),
    ("Banana Chips", "Snacks", "Crispy banana chips", 25, ""),
    ("Ladoos", "Snacks", "Sweet ladoos", 20, ""),
    ("Chocolates", "Snacks", "Delicious chocolates", 20, ""),
    ("Cakes", "Snacks", "Fresh cake", 40, ""),
    ("Popcorn", "Snacks", "Crunchy popcorn", 25, ""),

    # Drinks
    ("Chocolate Milkshake", "Drinks", "Chocolate milkshake", 60, ""),
    ("Vanilla Milkshake", "Drinks", "Vanilla milkshake", 50, ""),
    ("Strawberry Milkshake", "Drinks", "Strawberry milkshake", 60, ""),
    ("Nuts Milkshake", "Drinks", "Mixed nuts milkshake", 70, ""),
    ("Coffee Milkshake", "Drinks", "Coffee milkshake", 60, ""),
    ("Pineapple Milkshake", "Drinks", "Pineapple milkshake", 55, ""),
    ("Oreo Milkshake", "Drinks", "Oreo milkshake", 70, ""),
    ("Banana Milkshake", "Drinks", "Banana milkshake", 50, ""),
    ("Mango Milkshake", "Drinks", "Mango milkshake", 60, ""),
    ("Chocolate Peanut Butter Shake", "Drinks", "Chocolate peanut butter shake", 80, ""),
    ("Coconut Milkshake", "Drinks", "Coconut milkshake", 60, ""),
    ("Coffee", "Drinks", "Hot coffee", 15, ""),
    ("Tea", "Drinks", "Hot tea", 12, ""),
    ("Boost", "Drinks", "Boost drink", 25, ""),
    ("Malt", "Drinks", "Malt drink", 25, ""),
    ("Healthy Drink", "Drinks", "Healthy refreshing drink", 30, ""),
    ("Horlicks", "Drinks", "Horlicks drink", 25, ""),
    ("Complan", "Drinks", "Complan drink", 25, ""),

    # Desserts
    ("Cakes", "Desserts", "Fresh delicious cake", 50, ""),
    ("Brownies", "Desserts", "Chocolate brownies", 60, ""),
    ("Cookies", "Desserts", "Fresh cookies", 20, ""),
    ("Ice Creams", "Desserts", "Creamy ice cream", 40, ""),
    ("Cupcakes", "Desserts", "Sweet cupcakes", 35, ""),
    ("Pudding", "Desserts", "Delicious pudding", 40, ""),
    ("Kulfi", "Desserts", "Traditional kulfi", 25, ""),
    ("Macaroon", "Desserts", "Sweet macaroon", 30, ""),

    # Fast Food
    ("Pizza", "Fast Food", "Delicious pizza", 100, ""),
    ("Burger", "Fast Food", "Fresh burger", 70, "")
]


def initialize_menu():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS app_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT
        )
    """)

    cursor = connection.execute("""
        SELECT setting_value FROM app_settings
        WHERE setting_key = 'menu_version'
    """)
    version = cursor.fetchone()

    if version and version[0] == "2":
        connection.close()
        return

    order_count = connection.execute(
        "SELECT COUNT(*) FROM order_items"
    ).fetchone()[0]

    if order_count > 0:
        connection.close()
        raise RuntimeError(
            "Menu update stopped because order history already exists."
        )

    connection.execute("DELETE FROM menu_items")

    connection.executemany("""
        INSERT INTO menu_items
        (item_name, category, description, price, image_path)
        VALUES (?, ?, ?, ?, ?)
    """, MENU_ITEMS)

    connection.execute("""
        INSERT OR REPLACE INTO app_settings
        (setting_key, setting_value)
        VALUES ('menu_version', '2')
    """)

    connection.commit()
    connection.close()


def get_menu_items(category="All", search=""):
    connection = sqlite3.connect(DB_PATH)

    if category == "All":
        cursor = connection.execute("""
            SELECT item_id, item_name, category,
                   description, price, image_path
            FROM menu_items
            WHERE is_available = 1
            AND item_name LIKE ?
            ORDER BY category, item_name
        """, ("%" + search + "%",))
    else:
        cursor = connection.execute("""
            SELECT item_id, item_name, category,
                   description, price, image_path
            FROM menu_items
            WHERE is_available = 1
            AND category = ?
            AND item_name LIKE ?
            ORDER BY item_name
        """, (category, "%" + search + "%"))

    items = cursor.fetchall()
    connection.close()
    return items


def get_categories():
    connection = sqlite3.connect(DB_PATH)

    cursor = connection.execute("""
        SELECT DISTINCT category
        FROM menu_items
        WHERE is_available = 1
        ORDER BY category
    """)

    categories = [row[0] for row in cursor.fetchall()]
    connection.close()

    return ["All"] + categories
