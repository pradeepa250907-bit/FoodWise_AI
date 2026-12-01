import sqlite3
import streamlit as st
import pandas as pd

from database import DB_PATH


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def check_recipe_table():
    """Check the existing recipe_ingredients table without replacing it."""
    with get_connection() as conn:
        tables = {
            row[0] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "recipe_ingredients" not in tables:
            conn.execute("""
                CREATE TABLE recipe_ingredients (
                    recipe_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    menu_item_id INTEGER NOT NULL,
                    inventory_id INTEGER NOT NULL,
                    quantity_required REAL NOT NULL CHECK(quantity_required > 0),
                    FOREIGN KEY(menu_item_id) REFERENCES menu_items(item_id),
                    FOREIGN KEY(inventory_id) REFERENCES inventory_items(inventory_id),
                    UNIQUE(menu_item_id, inventory_id)
                )
            """)
            conn.commit()

        columns = {
            row[1] for row in conn.execute(
                "PRAGMA table_info(recipe_ingredients)"
            ).fetchall()
        }
        required = {"recipe_id", "menu_item_id", "inventory_id", "quantity_required"}
        if not required.issubset(columns):
            raise RuntimeError(
                "Your existing recipe_ingredients table has a different structure. "
                "No database changes were made. Please share database.py."
            )


def get_food_options():
    with get_connection() as conn:
        return conn.execute("""
            SELECT item_id, item_name, category
            FROM menu_items
            ORDER BY item_name
        """).fetchall()


def get_ingredient_options():
    with get_connection() as conn:
        return conn.execute("""
            SELECT inventory_id, item_name, unit, quantity
            FROM inventory_items
            ORDER BY item_name
        """).fetchall()


def save_recipe_ingredient(menu_item_id, inventory_id, quantity_required):
    if quantity_required <= 0:
        return False, "Required quantity must be greater than zero."

    check_recipe_table()
    with get_connection() as conn:
        existing = conn.execute("""
            SELECT recipe_id FROM recipe_ingredients
            WHERE menu_item_id = ? AND inventory_id = ?
        """, (menu_item_id, inventory_id)).fetchone()

        if existing:
            conn.execute("""
                UPDATE recipe_ingredients
                SET quantity_required = ?
                WHERE recipe_id = ?
            """, (quantity_required, existing[0]))
            message = "Ingredient quantity updated in the recipe."
        else:
            conn.execute("""
                INSERT INTO recipe_ingredients
                (menu_item_id, inventory_id, quantity_required)
                VALUES (?, ?, ?)
            """, (menu_item_id, inventory_id, quantity_required))
            message = "Ingredient added to the recipe."

        conn.commit()
    return True, message


def remove_recipe_ingredient(recipe_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM recipe_ingredients WHERE recipe_id = ?",
            (recipe_id,)
        )
        conn.commit()


def get_recipe_rows(menu_item_id=None):
    check_recipe_table()
    query = """
        SELECT
            r.recipe_id,
            m.item_name AS Food,
            i.item_name AS Ingredient,
            r.quantity_required AS Required_Quantity,
            i.unit AS Unit,
            i.quantity AS Available_Stock
        FROM recipe_ingredients r
        JOIN menu_items m ON m.item_id = r.menu_item_id
        JOIN inventory_items i ON i.inventory_id = r.inventory_id
    """
    params = ()
    if menu_item_id is not None:
        query += " WHERE r.menu_item_id = ?"
        params = (menu_item_id,)
    query += " ORDER BY m.item_name, i.item_name"

    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def show_recipe_page():
    st.title("Recipe & Ingredient Mapping")
    st.caption(
        "Connect each canteen food item to the grocery ingredients needed "
        "to prepare one unit."
    )

    try:
        check_recipe_table()
        foods = get_food_options()
        ingredients = get_ingredient_options()
    except Exception as error:
        st.error(f"Unable to open recipe setup: {error}")
        return

    if not foods:
        st.warning("Add food items in Menu Management first.")
        return
    if not ingredients:
        st.warning("Add grocery items in Grocery Inventory first.")
        return

    food_labels = {
        f"{name} ({category}) — ID {food_id}": food_id
        for food_id, name, category in foods
    }
    ingredient_labels = {
        f"{name} — {unit} (Available: {stock:g}) — ID {ingredient_id}":
            ingredient_id
        for ingredient_id, name, unit, stock in ingredients
    }

    add_tab, view_tab = st.tabs(["Add / Update Recipe", "View Recipes"])

    with add_tab:
        st.subheader("Map an ingredient to a food item")
        with st.form("recipe_ingredient_form"):
            selected_food = st.selectbox(
                "Food item", list(food_labels.keys())
            )
            selected_ingredient = st.selectbox(
                "Grocery ingredient", list(ingredient_labels.keys())
            )
            required_qty = st.number_input(
                "Quantity required for ONE food item",
                min_value=0.001,
                value=1.0,
                step=0.5,
                format="%.3f",
                help="Use the same unit shown for the grocery item, such as grams, ml or pieces."
            )
            submitted = st.form_submit_button("Save Ingredient Mapping")

        if submitted:
            try:
                success, message = save_recipe_ingredient(
                    food_labels[selected_food],
                    ingredient_labels[selected_ingredient],
                    required_qty
                )
                if success:
                    st.success(message)
                else:
                    st.error(message)
            except Exception as error:
                st.error(f"Could not save mapping: {error}")

    with view_tab:
        st.subheader("Saved recipe details")
        all_rows = get_recipe_rows()
        if all_rows.empty:
            st.info("No recipe ingredients have been mapped yet.")
        else:
            st.dataframe(all_rows.drop(columns=["recipe_id"]), use_container_width=True)
            st.caption(
                "The required quantity is for one serving. Stock is displayed for reference only."
            )

            recipe_ids = all_rows["recipe_id"].tolist()
            labels = {
                int(row.recipe_id):
                    f"{row.Food} — {row.Ingredient}"
                for row in all_rows.itertuples()
            }
            selected_id = st.selectbox(
                "Select a mapping to remove",
                recipe_ids,
                format_func=lambda value: labels[int(value)]
            )
            if st.button("Remove Selected Mapping"):
                remove_recipe_ingredient(selected_id)
                st.success("Recipe mapping removed.")
                st.rerun()
