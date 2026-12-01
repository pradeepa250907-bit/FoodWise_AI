import sqlite3
import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import DB_PATH


# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ==================================================
# ADD EXPENSE
# ==================================================

def add_expense(category, amount, description, expense_date):
    connection = get_connection()
    connection.execute("""
        INSERT INTO expenses (
            category, amount, description, expense_date
        )
        VALUES (?, ?, ?, ?)
    """, (
        category,
        amount,
        description,
        expense_date.isoformat()
    ))
    connection.commit()
    connection.close()


# ==================================================
# GET EXPENSES
# ==================================================

def get_expenses(start_date=None, end_date=None):
    connection = get_connection()

    if start_date and end_date:
        records = connection.execute("""
            SELECT expense_id, category, amount,
                   description, expense_date
            FROM expenses
            WHERE date(expense_date) BETWEEN ? AND ?
            ORDER BY expense_date DESC
        """, (
            start_date.isoformat(),
            end_date.isoformat()
        )).fetchall()
    else:
        records = connection.execute("""
            SELECT expense_id, category, amount,
                   description, expense_date
            FROM expenses
            ORDER BY expense_date DESC
        """).fetchall()

    connection.close()
    return records


# ==================================================
# GET PAID SALES
# ==================================================

def get_sales(start_date=None, end_date=None):
    connection = get_connection()

    if start_date and end_date:
        result = connection.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM orders
            WHERE payment_status = 'Paid'
              AND date(created_at) BETWEEN ? AND ?
        """, (
            start_date.isoformat(),
            end_date.isoformat()
        )).fetchone()
    else:
        result = connection.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM orders
            WHERE payment_status = 'Paid'
        """).fetchone()

    connection.close()
    return float(result[0] or 0)


# ==================================================
# GET EMPLOYEE WAGES
# ==================================================

def get_employee_wages(start_date=None, end_date=None):
    connection = get_connection()

    if start_date and end_date:
        result = connection.execute("""
            SELECT COALESCE(
                SUM(a.hours_worked * s.hourly_wage), 0
            )
            FROM attendance a
            JOIN staff s ON a.staff_id = s.staff_id
            WHERE date(a.attendance_date) BETWEEN ? AND ?
        """, (
            start_date.isoformat(),
            end_date.isoformat()
        )).fetchone()
    else:
        result = connection.execute("""
            SELECT COALESCE(
                SUM(a.hours_worked * s.hourly_wage), 0
            )
            FROM attendance a
            JOIN staff s ON a.staff_id = s.staff_id
        """).fetchone()

    connection.close()
    return float(result[0] or 0)


# ==================================================
# FINANCE SUMMARY
# ==================================================

def get_finance_summary(start_date=None, end_date=None):
    sales = get_sales(start_date, end_date)
    expenses = get_expenses(start_date, end_date)

    total_expenses = sum(
        float(record[2] or 0) for record in expenses
    )
    wages = get_employee_wages(start_date, end_date)
    total_cost = total_expenses + wages

    return {
        "sales": sales,
        "expenses": total_expenses,
        "wages": wages,
        "total_cost": total_cost,
        "profit": sales - total_cost
    }


# ==================================================
# FINANCE DASHBOARD
# ==================================================

def show_finance_dashboard():
    st.subheader("Financial Overview")

    period = st.selectbox(
        "Select Financial Period",
        ["Today", "Last 7 Days", "This Month", "All Time"]
    )

    today = date.today()

    if period == "Today":
        start_date, end_date = today, today
    elif period == "Last 7 Days":
        start_date, end_date = today - timedelta(days=6), today
    elif period == "This Month":
        start_date, end_date = today.replace(day=1), today
    else:
        start_date, end_date = None, None

    summary = get_finance_summary(start_date, end_date)

    col1, col2 = st.columns(2)
    col1.metric("Total Sales", f"₹{summary['sales']:,.2f}")
    col2.metric("Recorded Expenses", f"₹{summary['expenses']:,.2f}")

    col3, col4 = st.columns(2)
    col3.metric("Estimated Employee Wages", f"₹{summary['wages']:,.2f}")
    col4.metric("Total Recorded Costs", f"₹{summary['total_cost']:,.2f}")

    st.divider()
    st.subheader("Estimated Financial Result")

    if summary["profit"] > 0:
        st.success(f"Estimated Surplus: ₹{summary['profit']:,.2f}")
    elif summary["profit"] < 0:
        st.error(f"Estimated Loss: ₹{abs(summary['profit']):,.2f}")
    else:
        st.info("Sales and recorded costs are equal.")

    st.caption(
        "This is an estimate using paid orders, recorded expenses "
        "and attendance-based wages. It is not a complete accounting statement."
    )


# ==================================================
# ADD EXPENSE PAGE
# ==================================================

def show_add_expense():
    st.subheader("Record a New Expense")

    with st.form("expense_form"):
        category = st.selectbox(
            "Expense Category",
            [
                "Groceries", "Vegetables", "Fruits",
                "Milk and Dairy", "Gas", "Electricity",
                "Water", "Maintenance", "Cleaning Supplies",
                "Equipment", "Transportation", "Other"
            ]
        )

        amount = st.number_input(
            "Expense Amount (₹)",
            min_value=0.0,
            value=0.0,
            step=10.0
        )

        description = st.text_area(
            "Expense Description",
            placeholder="Enter details about this expense..."
        )

        expense_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        submitted = st.form_submit_button("Save Expense")

        if submitted:
            if amount <= 0:
                st.error("Enter an amount greater than zero.")
            elif not description.strip():
                st.error("Please enter an expense description.")
            elif expense_date > date.today():
                st.error("Expense date cannot be in the future.")
            else:
                try:
                    add_expense(
                        category, amount,
                        description.strip(), expense_date
                    )
                    st.success("Expense recorded successfully!")
                    st.rerun()
                except sqlite3.Error as error:
                    st.error(f"Database error: {error}")


# ==================================================
# EXPENSE HISTORY
# ==================================================

def show_expense_history():
    st.subheader("Expense History")

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "From Date",
            value=date.today().replace(day=1),
            key="expense_start_date"
        )

    with col2:
        end_date = st.date_input(
            "To Date",
            value=date.today(),
            key="expense_end_date"
        )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")
        return

    records = get_expenses(start_date, end_date)

    if records:
        dataframe = pd.DataFrame(
            records,
            columns=[
                "Expense ID", "Category", "Amount",
                "Description", "Date"
            ]
        )
        st.dataframe(
            dataframe,
            use_container_width=True,
            hide_index=True
        )

        total = sum(float(record[2] or 0) for record in records)
        st.metric(
            "Total Expenses in Selected Period",
            f"₹{total:,.2f}"
        )
    else:
        st.info("No expenses found for this period.")


# ==================================================
# FINANCIAL REPORT
# ==================================================

def show_financial_report():
    st.subheader("Financial Report")

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Report From",
            value=date.today().replace(day=1),
            key="finance_start_date"
        )

    with col2:
        end_date = st.date_input(
            "Report To",
            value=date.today(),
            key="finance_end_date"
        )

    if start_date > end_date:
        st.error("Invalid date range.")
        return

    summary = get_finance_summary(start_date, end_date)

    report = pd.DataFrame([
        {"Financial Category": "Paid Sales", "Amount": summary["sales"]},
        {"Financial Category": "Other Recorded Expenses", "Amount": summary["expenses"]},
        {"Financial Category": "Estimated Employee Wages", "Amount": summary["wages"]},
        {"Financial Category": "Total Recorded Costs", "Amount": summary["total_cost"]},
        {"Financial Category": "Estimated Surplus / Loss", "Amount": summary["profit"]}
    ])

    st.dataframe(
        report,
        use_container_width=True,
        hide_index=True
    )

    csv_data = report.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Financial Report (CSV)",
        data=csv_data,
        file_name="foodwise_financial_report.csv",
        mime="text/csv"
    )


# ==================================================
# MAIN FINANCE PAGE
# ==================================================

def show_finance_page():
    st.title("Finance & Expense Management")
    st.write(
        "Monitor canteen income, expenses and estimated financial performance."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Finance Dashboard",
        "Add Expense",
        "Expense History",
        "Financial Report"
    ])

    with tab1:
        show_finance_dashboard()

    with tab2:
        show_add_expense()

    with tab3:
        show_expense_history()

    with tab4:
        show_financial_report()
