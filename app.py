
import streamlit as st
from datetime import date, time, datetime, timedelta
from theme import apply_theme, show_brand
from auth import register_student, login_user
from menu import initialize_menu, get_menu_items, get_categories
from orders import place_order, get_student_orders, get_order_items

st.set_page_config(
    page_title="FoodWise AI",
    page_icon="🍽️",
    layout="wide"
)

# ---------------- COLOUR THEME ----------------

st.markdown("""
<style>
.stApp {
    background-color: #FADADD;
}

h1, h2, h3, h4 {
    color: #800020 !important;
}

p, label {
    color: #555555;
}

div.stButton > button {
    background-color: #800020 !important;
    color: #FFFFFF !important;
    border: 2px solid #800020 !important;
    border-radius: 10px;
    padding: 8px 18px;
    font-weight: bold;
}

div.stButton > button:hover {
    background-color: #87CEEB !important;
    color: #800020 !important;
    border: 2px solid #87CEEB !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 15px;
    padding: 12px;
    border: 1px solid #E8B8C0;
}

.highlight {
    background-color: #87CEEB;
    color: #800020;
    padding: 12px;
    border-radius: 10px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ---------------- INITIALIZE ----------------

initialize_menu()

if "user" not in st.session_state:
    st.session_state.user = None

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "last_order" not in st.session_state:
    st.session_state.last_order = None

if "page" not in st.session_state:
    st.session_state.page = "Menu"


# ---------------- HEADER ----------------

st.title("🍽️ FoodWise AI")

st.markdown("""
<div class="highlight">
GOOD FOOD. SMART ORDERING.
</div>
""", unsafe_allow_html=True)


# ---------------- LOGGED IN STUDENT ----------------

if st.session_state.user:

    user = st.session_state.user
    student_id = user["user_id"]

    st.sidebar.title("FoodWise AI")
    st.sidebar.write("Welcome, " + user["full_name"])

    page = st.sidebar.radio(
        "Student Navigation",
        ["Menu", "My Cart", "My Orders"]
    )

    st.session_state.page = page

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.session_state.cart = {}
        st.session_state.last_order = None
        st.rerun()

    # ==================================================
    # MENU PAGE
    # ==================================================

    if page == "Menu":

        st.header("Discover Our Menu")

        search = st.text_input(
            "🔍 Search food",
            placeholder="Search Dosa, Pizza, Coffee..."
        )

        categories = get_categories()

        selected_category = st.selectbox(
            "Select Category",
            categories
        )

        food_items = get_menu_items(
            selected_category,
            search
        )

        st.divider()

        if food_items:

            columns = st.columns(3)

            for index, item in enumerate(food_items):

                (
                    item_id,
                    name,
                    category,
                    description,
                    price,
                    image_path
                ) = item

                with columns[index % 3]:

                    with st.container(border=True):

                        if image_path:
                            st.image(
                                image_path,
                                use_container_width=True
                            )
                        else:
                            st.markdown(
                                "<div style='background:#FADADD;"
                                "padding:35px;text-align:center;"
                                "border-radius:10px;font-size:45px;'>"
                                "🍽️</div>",
                                unsafe_allow_html=True
                            )

                        st.subheader(name)
                        st.caption(category)
                        st.write(description)
                        st.markdown(
                            f"### ₹{price:.2f}"
                        )

                        quantity = st.number_input(
                            "Quantity",
                            min_value=1,
                            max_value=10,
                            value=1,
                            key=f"qty_{item_id}"
                        )

                        if st.button(
                            "Add to Cart +",
                            key=f"add_{item_id}",
                            use_container_width=True
                        ):

                            if item_id in st.session_state.cart:
                                st.session_state.cart[item_id]["quantity"] += quantity
                            else:
                                st.session_state.cart[item_id] = {
                                    "name": name,
                                    "price": price,
                                    "quantity": quantity
                                }

                            st.success(name + " added to cart!")

        else:
            st.info("No food items found.")

    # ==================================================
    # CART AND CHECKOUT PAGE
    # ==================================================

    elif page == "My Cart":

        st.header("🛒 My Cart")

        cart = st.session_state.cart

        if cart:

            total = 0

            for item_id in list(cart.keys()):

                item = cart[item_id]

                st.subheader(item["name"])

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.write(
                        f"Price: ₹{item['price']:.2f}"
                    )

                with col2:

                    new_quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        max_value=10,
                        value=item["quantity"],
                        key=f"cart_qty_{item_id}"
                    )

                    item["quantity"] = new_quantity

                with col3:

                    if st.button(
                        "Remove",
                        key=f"remove_{item_id}"
                    ):
                        del st.session_state.cart[item_id]
                        st.rerun()

                amount = item["price"] * item["quantity"]
                total += amount

                st.write(
                    f"Item total: ₹{amount:.2f}"
                )

                st.divider()

            st.subheader(f"Total Amount: ₹{total:.2f}")

            st.markdown("### Choose Pickup Date and Time")

            pickup_date = st.date_input(
                "Pickup Date",
                min_value=date.today(),
                value=date.today()
            )

            pickup_time = st.time_input(
                "Pickup Time",
                value=(datetime.now() + timedelta(hours=1)).time()
            )

            pickup_datetime = datetime.combine(
                pickup_date,
                pickup_time
            )

            if st.button(
                "Place Order",
                use_container_width=True
            ):

                if pickup_datetime <= datetime.now():

                    st.error(
                        "Please select a future pickup time."
                    )

                else:

                    success, message, order_number = place_order(
                        student_id,
                        st.session_state.cart,
                        pickup_datetime.strftime("%Y-%m-%d %H:%M")
                    )

                    if success:

                        st.session_state.last_order = order_number
                        st.session_state.cart = {}

                        st.success(message)

                        st.rerun()

                    else:

                        st.error(message)

        else:

            st.info("Your cart is empty. Visit the Menu to add food.")

    # ==================================================
    # MY ORDERS PAGE
    # ==================================================

    elif page == "My Orders":

        st.header("📦 My Orders")

        if st.session_state.last_order:

            st.success(
                "Your latest order number: "
                + st.session_state.last_order
            )

        orders = get_student_orders(student_id)

        if orders:

            for order in orders:

                (
                    order_id,
                    order_number,
                    pickup_time,
                    status,
                    payment_status,
                    total_amount,
                    created_at
                ) = order

                with st.expander(
                    f"{order_number} | ₹{total_amount:.2f} | {status}"
                ):

                    st.write("Pickup time:", pickup_time)
                    st.write("Order status:", status)
                    st.write("Payment status:", payment_status)
                    st.write("Created at:", created_at)

                    st.markdown("**Ordered Items**")

                    items = get_order_items(order_id)

                    for item in items:

                        name, price, quantity, line_total = item

                        st.write(
                            f"{name} × {quantity} "
                            f"= ₹{line_total:.2f}"
                        )

        else:

            st.info("You have not placed any orders yet.")


# ---------------- LOGIN AND REGISTRATION ----------------

else:

    login_tab, register_tab = st.tabs([
        "Student Login",
        "Student Registration"
    ])

    with login_tab:

        st.subheader("Student Login")

        email = st.text_input(
            "Email Address",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login"):

            user = login_user(email, password)

            if user is None:
                st.error("Invalid email or password.")

            elif user["role"] != "student":
                st.error("Please use management login.")

            else:
                st.session_state.user = user
                st.rerun()

    with register_tab:

        st.subheader("Create Student Account")

        name = st.text_input(
            "Full Name",
            key="register_name"
        )

        new_email = st.text_input(
            "Email Address",
            key="register_email"
        )

        new_password = st.text_input(
            "Create Password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        if st.button("Register"):

            if not name or not new_email or not new_password:
                st.error("Please fill all fields.")

            elif new_password != confirm_password:
                st.error("Passwords do not match.")

            else:

                success, message = register_student(
                    name,
                    new_email,
                    new_password
                )

                if success:
                    st.success(message)
                    st.info("You can now log in.")
                else:
                    st.error(message)


# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    "<center style='color:#800020;'>"
    "FoodWise AI | Intelligent Canteen Management"
    "</center>",
    unsafe_allow_html=True
)
