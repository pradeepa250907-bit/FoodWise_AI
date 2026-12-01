
import sqlite3
import secrets
from datetime import datetime

from database import DB_PATH


def place_order(student_id, cart, pickup_time):
    """
    Save a student's order and its food items in SQLite.

    Returns:
        success, message, order_number
    """

    if not cart:
        return False, "Your cart is empty.", None

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        cursor = connection.cursor()

        # Confirm that the student exists
        cursor.execute(
            "SELECT user_id FROM users WHERE user_id = ? AND role = 'student'",
            (student_id,)
        )

        if cursor.fetchone() is None:
            return False, "Student account was not found.", None

        # Validate pickup time
        try:
            pickup_datetime = datetime.fromisoformat(pickup_time)
        except (ValueError, TypeError):
            return False, "Invalid pickup date or time.", None

        if pickup_datetime <= datetime.now():
            return False, "Please select a future pickup time.", None

        # Verify food items and calculate prices from the database
        verified_items = []
        total_amount = 0

        for item_id, cart_item in cart.items():

            try:
                item_id = int(item_id)
                quantity = int(cart_item["quantity"])
            except (ValueError, TypeError, KeyError):
                return False, "Invalid cart item.", None

            if quantity < 1 or quantity > 10:
                return False, "Invalid item quantity.", None

            cursor.execute("""
                SELECT item_name, price
                FROM menu_items
                WHERE item_id = ?
                AND is_available = 1
            """, (item_id,))

            food = cursor.fetchone()

            if food is None:
                return False, "A selected food item is unavailable.", None

            item_name, unit_price = food
            line_total = unit_price * quantity

            verified_items.append((
                item_id,
                item_name,
                unit_price,
                quantity,
                line_total
            ))

            total_amount += line_total

        # Generate a unique order number
        order_number = None

        for attempt in range(5):
            candidate = (
                "FW"
                + datetime.now().strftime("%y%m%d%H%M%S")
                + secrets.token_hex(2).upper()
            )

            cursor.execute(
                "SELECT order_id FROM orders WHERE order_number = ?",
                (candidate,)
            )

            if cursor.fetchone() is None:
                order_number = candidate
                break

        if order_number is None:
            return False, "Could not generate an order number. Try again.", None

        # Save the main order
        cursor.execute("""
            INSERT INTO orders (
                order_number,
                student_id,
                pickup_time,
                status,
                payment_status,
                total_amount
            )
            VALUES (?, ?, ?, 'Pending', 'Unpaid', ?)
        """, (
            order_number,
            student_id,
            pickup_datetime.strftime("%Y-%m-%d %H:%M"),
            total_amount
        ))

        order_id = cursor.lastrowid

        # Save individual food items
        for item in verified_items:

            item_id, name, price, quantity, line_total = item

            cursor.execute("""
                INSERT INTO order_items (
                    order_id,
                    item_id,
                    item_name,
                    unit_price,
                    quantity,
                    line_total
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                order_id,
                item_id,
                name,
                price,
                quantity,
                line_total
            ))

        connection.commit()

        return (
            True,
            "Your order has been placed successfully!",
            order_number
        )

    except sqlite3.Error as error:

        connection.rollback()

        return (
            False,
            "Database error: " + str(error),
            None
        )

    finally:
        connection.close()


def get_student_orders(student_id):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.execute("""
        SELECT
            order_id,
            order_number,
            pickup_time,
            status,
            payment_status,
            total_amount,
            created_at
        FROM orders
        WHERE student_id = ?
        ORDER BY order_id DESC
    """, (student_id,))

    orders = cursor.fetchall()
    connection.close()

    return orders


def get_order_items(order_id):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.execute("""
        SELECT
            item_name,
            unit_price,
            quantity,
            line_total
        FROM order_items
        WHERE order_id = ?
    """, (order_id,))

    items = cursor.fetchall()
    connection.close()

    return items
