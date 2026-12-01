# FoodWise AI – Intelligent Canteen Management and Pre-Ordering System

## Project Overview
FoodWise AI is a web-based canteen management and food pre-ordering application developed using Python, Streamlit and SQLite.

The system connects students and canteen management through a single platform. Students can browse food items, add items to their cart and place orders with a preferred pickup time. Management can handle orders, inventory, employees, suppliers, expenses and food waste.

## Problem Statement
Traditional canteen management often involves manual ordering, billing, inventory tracking and record maintenance. This can lead to long queues, inefficient stock management and difficulties in tracking daily operations.

FoodWise AI aims to simplify these activities through an integrated digital platform.

## Objectives
- Provide an online food ordering system for students.
- Reduce manual order processing.
- Support efficient canteen inventory management.
- Track food waste and expiry dates.
- Maintain employee attendance and wage records.
- Manage suppliers and expenses.
- Provide a centralized management dashboard.

## Main Features

### Student Portal
- Student registration and login.
- Food menu browsing and searching.
- Shopping cart and price calculation.
- Food pre-ordering with pickup time.
- Unique order number generation.
- Order history and status tracking.

### Management Portal
- Dashboard and order management.
- Menu management.
- Grocery inventory and expiry tracking.
- Food waste tracking.
- Employee management and attendance.
- Finance and expense management.
- Supplier management.
- Recipe and ingredient mapping.

## Technologies Used
- Python
- Streamlit
- SQLite
- Pandas
- NumPy
- Plotly
- Pillow

## Project Structure
- `app.py` – Student portal
- `management.py` – Management portal
- `database.py` – Database setup
- `auth.py` – Authentication
- `menu.py` – Menu operations
- `orders.py` – Order processing
- `inventory.py` – Grocery inventory
- `food_waste.py` – Food waste tracking
- `employee.py` – Employee management
- `finance.py` – Finance and expenses
- `supplier.py` – Supplier management
- `recipes.py` – Recipe and ingredient mapping
- `theme.py` – Application styling

## Installation and Execution

1. Install Python.
2. Install the required Python packages.
3. Open the project folder in PowerShell.
4. Activate the virtual environment.
5. Run the student portal:

   `python -m streamlit run app.py`

6. Run the management portal in another terminal:

   `python -m streamlit run management.py`

## Database
The application uses SQLite to store student accounts, menu information, orders and management records.

The database file is created locally and should not be uploaded if it contains private information.

## Future Enhancements
- Deep learning-based food demand prediction.
- Food waste prediction.
- Advanced analytics and reporting.
- Deployment for multi-user college environments.

## Project Status
Core student ordering and management billing workflows have been implemented and tested.

## Developer
Developed as a college project by a B.Tech Artificial Intelligence and Data Science student.
