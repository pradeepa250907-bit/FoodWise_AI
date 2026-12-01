
import sqlite3
import streamlit as st
from pathlib import Path
from uuid import uuid4
from finance import show_finance_page
from supplier import show_supplier_page
from database import DB_PATH
from auth import login_user
from inventory import show_inventory_page
from food_waste import show_food_waste_page
from employee import show_employee_page
from theme import apply_theme, show_brand


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="FoodWise AI - Management",
    page_icon="🍽️",
    layout="wide"
)


# ==================================================
# APPLY SHARED THEME
# ==================================================

apply_theme()
show_brand()


# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ==================================================
# DASHBOARD
# ==================================================

def get_dashboard_data():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM orders
        WHERE status = 'Pending'
    """)
    pending_orders = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM orders
        WHERE status = 'Completed'
    """)
    completed_orders = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0)
        FROM orders
        WHERE payment_status = 'Paid'
    """)
    total_sales = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM orders
        WHERE date(created_at) = date('now', 'localtime')
    """)
    today_orders = cursor.fetchone()[0]

    connection.close()

    return (
        total_orders,
        pending_orders,
        completed_orders,
        total_sales,
        today_orders
    )


def show_dashboard():

    st.title("College Management Dashboard")

    ( total_orders,
        pending_orders,
        completed_orders,
        total_sales,
        today_orders
    ) = get_dashboard_data()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Orders", total_orders)
    col2.metric("Pending Orders", pending_orders)
    col3.metric("Completed Orders", completed_orders)

    col4, col5 = st.columns(2)

    col4.metric("Total Sales", f"₹{total_sales:.2f}")
    col5.metric("Today's Orders", today_orders)

    st.divider()

    st.subheader("Recent Orders")

    orders = get_orders()

    if orders:

        for order in orders[:10]:

            st.write(
                f"**{order[1]}** | {order[2]} | "
                f"₹{order[7]:.2f} | {order[5]}"
            )

    else:
        st.info("No orders have been placed yet.")


# ==================================================
# ORDER MANAGEMENT
# ==================================================

def get_orders():

    connection = get_connection()

    orders = connection.execute("""
        SELECT
            o.order_id,
            o.order_number,
            u.full_name,
            u.email,
            o.pickup_time,
            o.status,
            o.payment_status,
            o.total_amount,
            o.created_at
        FROM orders o
        JOIN users u ON o.student_id = u.user_id
        ORDER BY o.created_at DESC
    """).fetchall()

    connection.close()

    return orders


def get_order_details(order_id):

    connection = get_connection()

    items = connection.execute("""
        SELECT item_name, quantity, unit_price, line_total
        FROM order_items
        WHERE order_id = ?
    """, (order_id,)).fetchall()

    connection.close()

    return items


def mark_order_billed(order_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE orders
        SET status = 'Completed',
            payment_status = 'Paid',
            billed_at = CURRENT_TIMESTAMP
        WHERE order_id = ?
        AND status = 'Pending'
        AND payment_status = 'Unpaid'
    """, (order_id,))
    connection.commit()

    success = cursor.rowcount == 1

    connection.close()

    return success


def show_order_management():

    st.title("Order Management")

    filter_status = st.selectbox(
        "Filter Orders",
        ["All", "Pending", "Completed"]
    )

    orders = get_orders()

    if filter_status != "All":
        orders = [
            order for order in orders
            if order[5] == filter_status
        ]

    if not orders:

        st.info("No orders found.")

    else:

        for order in orders:

            (
                order_id,
                order_number,
                student_name,
                student_email,
                pickup_time,
                status,
                payment_status,
                total_amount,
                created_at
            ) = order

            with st.expander(
                f"{order_number} | {student_name} | ₹{total_amount:.2f}"
            ):

                st.write("**Student:**", student_name)
                st.write("**Email:**", student_email)
                st.write("**Pickup Time:**", pickup_time)
                st.write("**Order Status:**", status)
                st.write("**Payment Status:**", payment_status)

                st.subheader("Ordered Food")

                items = get_order_details(order_id)

                for item in items:
                    st.write(
                        f"{item[0]} × {item[1]} "
                        f"— ₹{item[3]:.2f}"
                    )

                st.write(f"**Total: ₹{total_amount:.2f}**")

                if status == "Pending" and payment_status == "Unpaid":

                    st.warning(
                        "Collect payment at the billing counter "
                        "before confirming this order."
                    )
                     if st.button(
                        "Confirm Payment & Complete Order",
                        key=f"bill_{order_id}"
                    ):

                        if mark_order_billed(order_id):
                            st.success("Order completed successfully!")
                            st.rerun()
                        else:
                            st.error("Unable to update this order.")

                else:
                    st.success("This order has already been processed.")


# ==================================================
# MENU MANAGEMENT
# ==================================================

def get_all_menu_items():

    connection = get_connection()

    items = connection.execute("""
        SELECT
            item_id,
            item_name,
            category,
            description,
            price,
            image_path,
            is_available,
            max_daily_quantity
        FROM menu_items
        ORDER BY category, item_name
    """).fetchall()

    connection.close()

    return items


def save_food_image(uploaded_file):

    if uploaded_file is None:
        return None

    assets_folder = Path(__file__).resolve().parent / "assets"
    assets_folder.mkdir(exist_ok=True)

    extension = Path(uploaded_file.name).suffix.lower()

    if extension not in [".png", ".jpg", ".jpeg", ".webp"]:
        raise ValueError("Unsupported image format.")

    filename = f"{uuid4().hex}{extension}"

    image_path = assets_folder / filename

    image_path.write_bytes(uploaded_file.getbuffer())

    return str(image_path)


def add_menu_item(
    name, category, description, price,
    image_path, available, max_quantity
):

    connection = get_connection()

    connection.execute("""
        INSERT INTO menu_items (
            item_name,
            category,
            description,
            price,
            image_path,
            is_available,
            max_daily_quantity
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        category,
        description,
        price,
        image_path,
        int(available),
        max_quantity
    ))
    
    connection.commit()
    connection.close()


def update_menu_item(
    item_id, name, category, description,
    price, image_path, available, max_quantity
):

    connection = get_connection()

    connection.execute("""
        UPDATE menu_items
        SET item_name = ?,
            category = ?,
            description = ?,
            price = ?,
            image_path = ?,
            is_available = ?,
            max_daily_quantity = ?
        WHERE item_id = ?
    """, (
        name,
        category,
        description,
        price,
        image_path,
        int(available),
        max_quantity,
        item_id
    ))

    connection.commit()
    connection.close()


def show_menu_management():

    st.title("Menu Management")

    st.write("Manage canteen food items, prices and availability.")

    items = get_all_menu_items()

    st.subheader("Current Food Menu")

    if items:

        for item in items:

            (
                item_id,
                name,
                category,
                description,
                price,
                image_path,
                available,
                max_quantity
            ) = item
 col1, col2 = st.columns([1, 3])

            with col1:

                if image_path:

                    path = Path(image_path)

                    if path.exists():
                        st.image(str(path), width=130)

                    elif image_path.startswith(("http://", "https://")):
                        st.image(image_path, width=130)

            with col2:

                st.write(f"**{name}**")
                st.write(f"Category: {category}")
                st.write(f"Price: ₹{price:.2f}")
                st.write(
                    "Availability: "
                    + ("Available" if available else "Unavailable")
                )
                st.write(f"Maximum daily quantity: {max_quantity}")

            st.divider()

    else:
        st.info("No menu items found.")

    # ADD FOOD

    st.subheader("Add New Food Item")

    with st.form("add_food_form"):

        new_name = st.text_input("Food Name")

        new_category = st.selectbox(
            "Category",
            ["Breakfast", "Snacks", "Drinks", "Desserts", "Fast Food"]
        )

        new_description = st.text_area("Food Description")

        new_price = st.number_input(
            "Price (₹)", min_value=0.0, step=5.0
        )

        new_image = st.file_uploader(
            "Upload Food Image",
            type=["png", "jpg", "jpeg", "webp"],
            key="new_food_image"
        )

        new_available = st.checkbox(
            "Food is available", value=True
        )
        new_max_quantity = st.number_input(
            "Maximum Quantity Per Day",
            min_value=1,
            value=50
        )

        add_button = st.form_submit_button("Add Food Item")

        if add_button:

            if not new_name.strip():
                st.error("Enter a food name.")

            else:

                try:

                    image_path = save_food_image(new_image) or ""

                    add_menu_item(
                        new_name.strip(),
                        new_category,
                        new_description.strip(),
                        new_price,
                        image_path,
                        new_available,
                        new_max_quantity
                    )

                    st.success("Food item added successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Error: {error}")

    st.divider()

    # EDIT FOOD

    st.subheader("Edit Existing Food Item")

    items = get_all_menu_items()

    if items:

        item_options = {
            f"{item[1]} (ID: {item[0]})": item
            for item in items
        }

        selected_label = st.selectbox(
            "Select Food Item",
            list(item_options.keys())
        )

        selected = item_options[selected_label]

        (
            selected_id,
            old_name,
            old_category,
            old_description,
            old_price,
            old_image,
            old_available,
            old_max
        ) = selected

        categories = [
            "Breakfast", "Snacks", "Drinks", "Desserts", "Fast Food"
        ]

        with st.form("edit_food_form"):

            edit_name = st.text_input("Food Name", value=old_name)

            edit_category = st.selectbox(
                "Category",
                categories,
                index=(
                    categories.index(old_category)
                    if old_category in categories else 0
                )
            )

            edit_description = st.text_area(
                "Description", value=old_description or ""
            )

            edit_price = st.number_input(
                "Price (₹)",
                min_value=0.0,
                value=float(old_price),
                step=5.0
            )
            edit_image = st.file_uploader(
                "Upload New Image (Optional)",
                type=["png", "jpg", "jpeg", "webp"],
                key="edit_food_image"
            )

            edit_available = st.checkbox(
                "Food is available",
                value=bool(old_available)
            )

            edit_max = st.number_input(
                "Maximum Quantity Per Day",
                min_value=1,
                value=max(1, int(old_max or 50))
            )

            update_button = st.form_submit_button("Save Changes")

            if update_button:

                if not edit_name.strip():
                    st.error("Food name cannot be empty.")

                else:

                    try:

                        new_image_path = save_food_image(edit_image)

                        final_image = (
                            new_image_path
                            if new_image_path
                            else old_image
                        )

                        update_menu_item(
                            selected_id,
                            edit_name.strip(),
                            edit_category,
                            edit_description.strip(),
                            edit_price,
                            final_image,
                            edit_available,
                            edit_max
                        )

                        st.success("Food item updated successfully!")
                        st.rerun()

                    except Exception as error:
                        st.error(f"Error: {error}")

    else:
        st.info("Add a food item before editing.")
# ==================================================
# ADMIN LOGIN
# ==================================================

if "admin" not in st.session_state:
    st.session_state.admin = None


if st.session_state.admin is None:

    st.title("FoodWise AI")
    st.subheader("College Management Login")

    with st.form("admin_login_form"):

        email = st.text_input("Admin Email")

        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button("Login")

        if login_button:

            user = login_user(email, password)

            if user and user["role"] == "admin":

                st.session_state.admin = user
                st.rerun()

            else:
                st.error("Invalid admin email or password.")

    st.stop()


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("FoodWise AI")

st.sidebar.write(
    f"Welcome, {st.session_state.admin['full_name']}"
)

page = st.sidebar.radio(
    "Management Menu",
    [
        "Dashboard",
        "Order Management",
        "Menu Management",
        "Grocery Inventory",
        "Food Waste Tracking",
        "Employee Management"
    ]
)

if st.sidebar.button("Logout"):

    st.session_state.admin = None
    st.rerun()


# ==================================================
# OPEN SELECTED PAGE
# ==================================================

if page == "Dashboard":

    show_dashboard()

elif page == "Order Management":

    show_order_management()

elif page == "Menu Management":

    show_menu_management()

elif page == "Grocery Inventory":

    show_inventory_page()

elif page == "Food Waste Tracking":

    show_food_waste_page()

elif page == "Employee Management":

    show_employee_page()
# ==================================================
# FOOTER
# ==================================================

st.sidebar.divider()

st.sidebar.caption("FoodWise AI")

