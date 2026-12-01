
import sqlite3
import streamlit as st
from datetime import date

from database import DB_PATH


# ---------------- DATABASE ----------------

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_waste_table():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS food_waste (
            waste_id INTEGER PRIMARY KEY AUTOINCREMENT,
            menu_item_id INTEGER NOT NULL,
            food_name TEXT NOT NULL,
            record_date TEXT NOT NULL,
            prepared_quantity REAL NOT NULL,
            sold_quantity REAL NOT NULL,
            wasted_quantity REAL NOT NULL,
            reason TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (menu_item_id)
                REFERENCES menu_items(item_id)
        )
    """)

    connection.commit()
    connection.close()


# ---------------- MENU ITEMS ----------------

def get_food_items():

    connection = get_connection()

    items = connection.execute("""
        SELECT item_id, item_name
        FROM menu_items
        ORDER BY item_name
    """).fetchall()

    connection.close()

    return items


# ---------------- SAVE WASTE RECORD ----------------

def save_waste_record(
    item_id,
    food_name,
    record_date,
    prepared,
    sold,
    wasted,
    reason
):

    connection = get_connection()

    connection.execute("""
        INSERT INTO food_waste (
            menu_item_id,
            food_name,
            record_date,
            prepared_quantity,
            sold_quantity,
            wasted_quantity,
            reason
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        item_id,
        food_name,
        record_date,
        prepared,
        sold,
        wasted,
        reason
    ))

    connection.commit()
    connection.close()


# ---------------- GET WASTE RECORDS ----------------

def get_waste_records(selected_date=None):

    connection = get_connection()

    if selected_date:

        records = connection.execute("""
            SELECT
                waste_id,
                food_name,
                record_date,
                prepared_quantity,
                sold_quantity,
                wasted_quantity,
                reason
            FROM food_waste
            WHERE record_date = ?
            ORDER BY waste_id DESC
        """, (selected_date,)).fetchall()

    else:

        records = connection.execute("""
            SELECT
                waste_id,
                food_name,
                record_date,
                prepared_quantity,
                sold_quantity,
                wasted_quantity,
                reason
            FROM food_waste
            ORDER BY record_date DESC, waste_id DESC
        """).fetchall()

    connection.close()

    return records


# ---------------- FOOD WASTE PAGE ----------------

def show_food_waste_page():

    initialize_waste_table()

    st.title("♻️ Food Waste Tracking")

    st.write(
        "Record food preparation, sales and wastage "
        "to help reduce unnecessary food waste."
    )

    # ---------------- ADD RECORD ----------------

    st.subheader("Add Daily Food Record")

    food_items = get_food_items()

    if not food_items:

        st.warning(
            "No menu items found. Add food items in Menu Management first."
        )

        return

    item_options = {
        f"{item[1]} (ID: {item[0]})": item
        for item in food_items
    }

    with st.form("food_waste_form"):

        selected_label = st.selectbox(
            "Select Food Item",
            list(item_options.keys())
        )

        selected_item = item_options[selected_label]

        record_date = st.date_input(
            "Record Date",
            value=date.today()
        )

        prepared = st.number_input(
            "Quantity Prepared (portions)",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

        sold = st.number_input(
            "Quantity Sold (portions)",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

        wasted = st.number_input(
            "Quantity Wasted (portions)",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

        reason = st.selectbox(
            "Reason for Waste",
            [
                "Not applicable",
                "Excess preparation",
                "Low customer demand",
                "Expired food",
                "Food quality issue",
                "Preparation mistake",
                "Other"
            ]
        )

        notes = st.text_input(
            "Additional Notes (Optional)"
        )

        save_button = st.form_submit_button(
            "Save Food Record"
        )

        if save_button:

            if prepared <= 0:

                st.error("Prepared quantity must be greater than zero.")

            elif sold + wasted > prepared:

                st.error(
                    "Sold quantity plus wasted quantity "
                    "cannot exceed prepared quantity."
                )

            else:

                try:

                    final_reason = reason

                    if notes.strip():
                        final_reason += " - " + notes.strip()

                    save_waste_record(
                        selected_item[0],
                        selected_item[1],
                        record_date.isoformat(),
                        prepared,
                        sold,
                        wasted,
                        final_reason
                    )

                    st.success("Food record saved successfully!")

                    st.rerun()

                except Exception as error:

                    st.error(f"Could not save record: {error}")

    st.divider()

    # ---------------- DAILY REPORT ----------------

    st.subheader("Daily Food Waste Report")

    report_date = st.date_input(
        "Choose Report Date",
        value=date.today(),
        key="waste_report_date"
    )

    records = get_waste_records(report_date.isoformat())

    total_prepared = sum(row[3] for row in records)
    total_sold = sum(row[4] for row in records)
    total_wasted = sum(row[5] for row in records)

    leftover = total_prepared - total_sold - total_wasted

    waste_percentage = (
        (total_wasted / total_prepared) * 100
        if total_prepared > 0 else 0
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Prepared",
        f"{total_prepared:g} portions"
    )

    col2.metric(
        "Total Sold",
        f"{total_sold:g} portions"
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Total Wasted",
        f"{total_wasted:g} portions"
    )

    col4.metric(
        "Remaining",
        f"{leftover:g} portions"
    )

    st.metric(
        "Waste Percentage",
        f"{waste_percentage:.2f}%"
    )

    st.caption(
        "Waste percentage = (Total wasted ÷ Total prepared) × 100"
    )

    st.divider()

    # ---------------- RECORD DETAILS ----------------

    st.subheader("Food Waste Records")

    if records:

        for row in records:

            (
                waste_id,
                food_name,
                record_date,
                prepared,
                sold,
                wasted,
                reason
            ) = row

            with st.expander(
                f"{food_name} | {record_date}"
            ):

                st.write(f"Prepared: {prepared:g} portions")
                st.write(f"Sold: {sold:g} portions")
                st.write(f"Wasted: {wasted:g} portions")

                st.write(
                    f"Remaining: {prepared - sold - wasted:g} portions"
                )

                st.write(f"Reason: {reason or 'Not entered'}")

    else:

        st.info("No food waste records for this date.")

    st.divider()

    # ---------------- COMPLETE HISTORY ----------------

    st.subheader("All Food Waste History")

    all_records = get_waste_records()

    if all_records:

        for row in all_records:

            st.write(
                f"**{row[1]}** | Date: {row[2]} | "
                f"Prepared: {row[3]:g} | "
                f"Sold: {row[4]:g} | "
                f"Wasted: {row[5]:g}"
            )

    else:

        st.info("No food waste history available yet.")
