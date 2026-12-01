
import sqlite3
import streamlit as st
from datetime import date, timedelta

from database import DB_PATH


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_inventory_history():
    """Create a purchase history table without changing existing tables."""
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS inventory_transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            inventory_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit_cost REAL NOT NULL,
            supplier_name TEXT,
            purchase_date TEXT,
            expiry_date TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (inventory_id)
                REFERENCES inventory_items(inventory_id)
        )
    """)

    connection.commit()
    connection.close()


def get_inventory_items():
    connection = get_connection()

    items = connection.execute("""
        SELECT
            inventory_id,
            item_name,
            unit,
            quantity,
            reorder_level,
            unit_cost,
            supplier_name,
            purchase_date,
            expiry_date
        FROM inventory_items
        ORDER BY item_name
    """).fetchall()

    connection.close()
    return items


def add_inventory_item(
    name, unit, quantity, reorder_level,
    unit_cost, supplier, purchase_date, expiry_date
):
    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO inventory_items (
            item_name,
            unit,
            quantity,
            reorder_level,
            unit_cost,
            supplier_name,
            purchase_date,
            expiry_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name, unit, quantity, reorder_level,
        unit_cost, supplier, purchase_date, expiry_date
    ))

    inventory_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO inventory_transactions (
            inventory_id,
            transaction_type,
            quantity,
            unit_cost,
            supplier_name,
            purchase_date,
            expiry_date,
            notes
        )
        VALUES (?, 'Initial Stock', ?, ?, ?, ?, ?, ?)
    """, (
        inventory_id, quantity, unit_cost,
        supplier, purchase_date, expiry_date,
        "Initial inventory entry"
    ))

    connection.commit()
    connection.close()


def restock_inventory(
    inventory_id, quantity, unit_cost,
    supplier, purchase_date, expiry_date, notes
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE inventory_items
        SET quantity = quantity + ?,
            unit_cost = ?,
            supplier_name = ?,
            purchase_date = ?,
            expiry_date = ?
        WHERE inventory_id = ?
    """, (
        quantity, unit_cost, supplier,
        purchase_date, expiry_date, inventory_id
    ))

    if cursor.rowcount != 1:
        connection.close()
        return False

    cursor.execute("""
        INSERT INTO inventory_transactions (
            inventory_id,
            transaction_type,
            quantity,
            unit_cost,
            supplier_name,
            purchase_date,
            expiry_date,
            notes
        )
        VALUES (?, 'Restock', ?, ?, ?, ?, ?, ?)
    """, (
        inventory_id, quantity, unit_cost,
        supplier, purchase_date, expiry_date, notes
    ))

    connection.commit()
    connection.close()
    return True


def get_purchase_history():
    connection = get_connection()

    history = connection.execute("""
        SELECT
            t.transaction_id,
            i.item_name,
            t.transaction_type,
            t.quantity,
            i.unit,
            t.unit_cost,
            t.supplier_name,
            t.purchase_date,
            t.expiry_date,
            t.notes
        FROM inventory_transactions t
        JOIN inventory_items i
            ON t.inventory_id = i.inventory_id
        ORDER BY t.transaction_id DESC
    """).fetchall()

    connection.close()
    return history


def show_inventory_page():

    initialize_inventory_history()

    st.title("📦 Grocery Inventory Management")
    st.write("Manage grocery stock, purchases and expiry information.")

    items = get_inventory_items()

    # ---------------- SUMMARY ----------------

    total_items = len(items)

    low_stock_items = [
        item for item in items
        if item[3] <= item[4]
    ]

    today = date.today()

    expiring_items = []

    expired_items = []

    for item in items:

        if not item[8]:
            continue

        try:
            expiry = date.fromisoformat(item[8])

            if expiry < today:
                expired_items.append(item)

            elif expiry <= today + timedelta(days=7):
                expiring_items.append(item)

        except ValueError:
            pass

    inventory_value = sum(
        float(item[3] or 0) * float(item[5] or 0)
        for item in items
    )

    col1, col2 = st.columns(2)
    col1.metric("Total Grocery Items", total_items)
    col2.metric("Estimated Stock Value", f"₹{inventory_value:.2f}")

    col3, col4, col5 = st.columns(3)
    col3.metric("Low Stock Items", len(low_stock_items))
    col4.metric("Expiring Within 7 Days", len(expiring_items))
    col5.metric("Expired Items", len(expired_items))

    st.divider()

    # ---------------- ALERTS ----------------

    st.subheader("⚠️ Inventory Alerts")

    if low_stock_items:

        st.warning("The following items have reached their reorder level:")

        for item in low_stock_items:
            st.write(
                f"**{item[1]}** — Stock: {item[3]} {item[2]} "
                f"(Reorder level: {item[4]} {item[2]})"
            )

    else:
        st.success("No low-stock alerts.")

    if expired_items:

        st.error("The following items have passed their recorded expiry date:")

        for item in expired_items:
            st.write(f"**{item[1]}** — Expiry date: {item[8]}")

    if expiring_items:

        st.warning("The following items expire within the next 7 days:")

        for item in expiring_items:
            st.write(f"**{item[1]}** — Expiry date: {item[8]}")

    st.divider()

    # ---------------- CURRENT STOCK ----------------

    st.subheader("Current Grocery Stock")

    if items:

        for item in items:

            (
                inventory_id,
                name,
                unit,
                quantity,
                reorder_level,
                unit_cost,
                supplier,
                purchase_date,
                expiry_date
            ) = item

            with st.expander(name):

                col1, col2 = st.columns(2)

                col1.write(f"**Available Stock:** {quantity} {unit}")
                col1.write(f"**Reorder Level:** {reorder_level} {unit}")
                col1.write(f"**Unit Cost:** ₹{unit_cost:.2f}")

                col2.write(f"**Supplier:** {supplier or 'Not entered'}")
                col2.write(f"**Purchase Date:** {purchase_date or 'Not entered'}")
                col2.write(f"**Expiry Date:** {expiry_date or 'Not entered'}")

    else:
        st.info("No grocery items have been added yet.")

    st.divider()

    # ---------------- ADD NEW ITEM ----------------

    st.subheader("➕ Add New Grocery Item")

    with st.form("add_inventory_form"):

        name = st.text_input("Grocery Item Name")

        unit = st.selectbox(
            "Measurement Unit",
            ["kg", "gram", "litre", "ml", "packet", "piece", "box", "dozen"]
        )

        quantity = st.number_input(
            "Initial Quantity",
            min_value=0.0,
            value=1.0,
            step=1.0
        )

        reorder_level = st.number_input(
            "Minimum Stock / Reorder Level",
            min_value=0.0,
            value=5.0,
            step=1.0
        )

        unit_cost = st.number_input(
            "Cost Per Unit (₹)",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

        supplier = st.text_input("Supplier Name")

        purchase_date = st.date_input(
            "Purchase Date",
            value=date.today()
        )

        expiry_date = st.date_input(
            "Expiry Date (if applicable)",
            value=date.today() + timedelta(days=30)
        )

        add_button = st.form_submit_button("Add Grocery Item")

        if add_button:

            if not name.strip():
                st.error("Please enter the grocery item name.")

            elif expiry_date < purchase_date:
                st.error("Expiry date cannot be earlier than purchase date.")

            else:

                try:

                    add_inventory_item(
                        name.strip(),
                        unit,
                        quantity,
                        reorder_level,
                        unit_cost,
                        supplier.strip(),
                        purchase_date.isoformat(),
                        expiry_date.isoformat()
                    )

                    st.success(f"{name} added successfully!")
                    st.rerun()

                except sqlite3.IntegrityError:
                    st.error("Could not add this item. Check the item details.")

                except Exception as error:
                    st.error(f"Error: {error}")

    st.divider()

    # ---------------- RESTOCK ----------------

    st.subheader("🛒 Record a New Grocery Purchase")

    if items:

        item_choices = {
            f"{item[1]} (Current: {item[3]} {item[2]})": item
            for item in items
        }

        selected_label = st.selectbox(
            "Select Grocery Item",
            list(item_choices.keys())
        )

        selected_item = item_choices[selected_label]

        with st.form("restock_form"):

            restock_quantity = st.number_input(
                "Purchased Quantity",
                min_value=0.1,
                value=1.0,
                step=1.0
            )

            restock_cost = st.number_input(
                "New Cost Per Unit (₹)",
                min_value=0.0,
                value=float(selected_item[5] or 0),
                step=1.0
            )

            restock_supplier = st.text_input(
                "Supplier Name",
                value=selected_item[6] or ""
            )

            restock_date = st.date_input(
                "Purchase Date",
                value=date.today()
            )

            restock_expiry = st.date_input(
                "Expiry Date",
                value=date.today() + timedelta(days=30)
            )

            notes = st.text_input("Purchase Notes (Optional)")

            restock_button = st.form_submit_button("Update Stock")

            if restock_button:

                if restock_expiry < restock_date:
                    st.error("Expiry date cannot be earlier than purchase date.")

                else:

                    success = restock_inventory(
                        selected_item[0],
                        restock_quantity,
                        restock_cost,
                        restock_supplier.strip(),
                        restock_date.isoformat(),
                        restock_expiry.isoformat(),
                        notes.strip()
                    )

                    if success:
                        st.success("Stock updated and purchase recorded!")
                        st.rerun()
                    else:
                        st.error("Could not update the stock.")

    else:
        st.info("Add a grocery item before recording a purchase.")

    st.divider()

    # ---------------- PURCHASE HISTORY ----------------

    st.subheader("📋 Purchase History")

    history = get_purchase_history()

    if history:

        for record in history:

            (
                transaction_id,
                item_name,
                transaction_type,
                quantity,
                unit,
                cost,
                supplier,
                purchase_date,
                expiry_date,
                notes
            ) = record

            st.write(
                f"**{item_name}** | {transaction_type} | "
                f"{quantity} {unit} | ₹{cost:.2f} per {unit}"
            )

            st.caption(
                f"Supplier: {supplier or 'Not entered'} | "
                f"Purchase: {purchase_date or 'Not entered'} | "
                f"Expiry: {expiry_date or 'Not entered'}"
            )

            if notes:
                st.caption(f"Notes: {notes}")

            st.divider()

    else:
        st.info("No purchase records yet.")
