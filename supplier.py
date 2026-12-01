import sqlite3
import streamlit as st
import pandas as pd

from database import DB_PATH


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_supplier_table():
    """Create the supplier directory table without changing existing tables."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS suppliers (
                supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_name TEXT NOT NULL UNIQUE,
                contact_person TEXT,
                phone TEXT,
                email TEXT,
                address TEXT,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def get_suppliers():
    initialize_supplier_table()
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT supplier_id, supplier_name, contact_person, phone,
                   email, address, notes, created_at
            FROM suppliers
            ORDER BY supplier_name
            """,
            conn,
        )


def add_supplier(name, contact_person, phone, email, address, notes):
    initialize_supplier_table()
    name = name.strip()
    if not name:
        return False, "Supplier name is required."

    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO suppliers
                (supplier_name, contact_person, phone, email, address, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    contact_person.strip(),
                    phone.strip(),
                    email.strip(),
                    address.strip(),
                    notes.strip(),
                ),
            )
            conn.commit()
        return True, "Supplier added successfully."
    except sqlite3.IntegrityError:
        return False, "A supplier with this name already exists."


def update_supplier(supplier_id, contact_person, phone, email, address, notes):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE suppliers
            SET contact_person = ?, phone = ?, email = ?, address = ?, notes = ?
            WHERE supplier_id = ?
            """,
            (
                contact_person.strip(),
                phone.strip(),
                email.strip(),
                address.strip(),
                notes.strip(),
                int(supplier_id),
            ),
        )
        conn.commit()


def get_supplier_inventory():
    """Show inventory rows whose supplier_name matches a registered supplier."""
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT item_name AS Grocery,
                   quantity AS Current_Stock,
                   unit AS Unit,
                   unit_cost AS Unit_Cost,
                   purchase_date AS Last_Purchase_Date,
                   expiry_date AS Expiry_Date
            FROM inventory_items
            WHERE supplier_name IS NOT NULL AND TRIM(supplier_name) <> ''
            ORDER BY supplier_name, item_name
            """,
            conn,
        )


def show_supplier_page():
    initialize_supplier_table()

    st.title("Supplier Management")
    st.caption("Maintain supplier contacts and review the groceries associated with each supplier.")

    suppliers = get_suppliers()
    inventory = get_supplier_inventory()

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Registered Suppliers", len(suppliers))
    with col2:
        st.metric("Inventory Items With Supplier", len(inventory))

    add_tab, view_tab, edit_tab, inventory_tab = st.tabs(
        ["Add Supplier", "Supplier Directory", "Update Supplier", "Supplier Inventory"]
    )

    with add_tab:
        st.subheader("Add New Supplier")
        with st.form("add_supplier_form", clear_on_submit=True):
            name = st.text_input("Supplier Name *")
            contact = st.text_input("Contact Person")
            phone = st.text_input("Phone Number")
            email = st.text_input("Email Address")
            address = st.text_area("Address")
            notes = st.text_area("Notes")
            submitted = st.form_submit_button("Save Supplier")

            if submitted:
                success, message = add_supplier(
                    name, contact, phone, email, address, notes
                )
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    with view_tab:
        st.subheader("Registered Supplier Details")
        if suppliers.empty:
            st.info("No suppliers have been added yet.")
        else:
            display = suppliers.drop(columns=["supplier_id", "created_at"])
            st.dataframe(display, use_container_width=True, hide_index=True)
            csv_data = display.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Supplier List (CSV)",
                data=csv_data,
                file_name="foodwise_suppliers.csv",
                mime="text/csv",
            )

    with edit_tab:
        st.subheader("Update Supplier Details")
        if suppliers.empty:
            st.info("Add a supplier before trying to update one.")
        else:
            supplier_options = {
                f"{row['supplier_name']} (ID: {row['supplier_id']})": int(row["supplier_id"])
                for _, row in suppliers.iterrows()
            }
            selected_label = st.selectbox(
                "Choose Supplier", list(supplier_options.keys())
            )
            selected_id = supplier_options[selected_label]
            selected = suppliers.loc[
                suppliers["supplier_id"] == selected_id
            ].iloc[0]

            with st.form("update_supplier_form"):
                contact = st.text_input(
                    "Contact Person",
                    value="" if pd.isna(selected["contact_person"]) else str(selected["contact_person"]),
                )
                phone = st.text_input(
                    "Phone Number",
                    value="" if pd.isna(selected["phone"]) else str(selected["phone"]),
                )
                email = st.text_input(
                    "Email Address",
                    value="" if pd.isna(selected["email"]) else str(selected["email"]),
                )
                address = st.text_area(
                    "Address",
                    value="" if pd.isna(selected["address"]) else str(selected["address"]),
                )
                notes = st.text_area(
                    "Notes",
                    value="" if pd.isna(selected["notes"]) else str(selected["notes"]),
                )
                update_clicked = st.form_submit_button("Update Details")

                if update_clicked:
                    update_supplier(
                        selected_id, contact, phone, email, address, notes
                    )
                    st.success("Supplier details updated.")
                    st.rerun()

    with inventory_tab:
        st.subheader("Groceries by Supplier")
        if inventory.empty:
            st.info(
                "No inventory items have a supplier name recorded yet. "
                "Add or restock groceries in Grocery Inventory and enter the supplier name."
            )
        else:
            st.dataframe(inventory, use_container_width=True, hide_index=True)
            st.caption(
                "This view uses the supplier name stored in Grocery Inventory. "
                "The name should match the registered supplier name."
            )
