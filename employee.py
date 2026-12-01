
import sqlite3
import streamlit as st
from datetime import date, datetime, time
from database import DB_PATH


# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ==================================================
# INITIALIZE EMPLOYEE HISTORY
# ==================================================

def initialize_employee_history():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS staff_wage_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id INTEGER NOT NULL,
            hourly_wage REAL NOT NULL,
            effective_date TEXT NOT NULL,
            notes TEXT,
            FOREIGN KEY (staff_id) REFERENCES staff(staff_id)
        )
    """)

    connection.commit()
    connection.close()


# ==================================================
# GET EMPLOYEES
# ==================================================

def get_employees(active_only=False):

    connection = get_connection()

    if active_only:
        employees = connection.execute("""
            SELECT staff_id, staff_name, job_role,
                   hourly_wage, is_active
            FROM staff
            WHERE is_active = 1
            ORDER BY staff_name
        """).fetchall()
    else:
        employees = connection.execute("""
            SELECT staff_id, staff_name, job_role,
                   hourly_wage, is_active
            FROM staff
            ORDER BY staff_name
        """).fetchall()

    connection.close()
    return employees


# ==================================================
# ADD EMPLOYEE
# ==================================================

def add_employee(name, role, hourly_wage):

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO staff (
            staff_name,
            job_role,
            hourly_wage,
            is_active
        )
        VALUES (?, ?, ?, 1)
    """, (name, role, hourly_wage))

    staff_id = cursor.lastrowid

    connection.execute("""
        INSERT INTO staff_wage_history (
            staff_id,
            hourly_wage,
            effective_date,
            notes
        )
        VALUES (?, ?, ?, ?)
    """, (
        staff_id,
        hourly_wage,
        date.today().isoformat(),
        "Initial wage"
    ))

    connection.commit()
    connection.close()


# ==================================================
# UPDATE EMPLOYEE
# ==================================================

def update_employee(staff_id, name, role, wage, active):

    connection = get_connection()

    old_record = connection.execute("""
        SELECT hourly_wage
        FROM staff
        WHERE staff_id = ?
    """, (staff_id,)).fetchone()

    if old_record is None:
        connection.close()
        return False

    old_wage = float(old_record[0])

    connection.execute("""
        UPDATE staff
        SET staff_name = ?,
            job_role = ?,
            hourly_wage = ?,
            is_active = ?
        WHERE staff_id = ?
    """, (
        name,
        role,
        wage,
        int(active),
        staff_id
    ))

    if float(wage) != old_wage:

        connection.execute("""
            INSERT INTO staff_wage_history (
                staff_id,
                hourly_wage,
                effective_date,
                notes
            )
            VALUES (?, ?, ?, ?)
        """, (
            staff_id,
            wage,
            date.today().isoformat(),
            "Wage updated"
        ))

    connection.commit()
    connection.close()
    return True


# ==================================================
# ATTENDANCE FUNCTIONS
# ==================================================

def save_attendance(
    staff_id,
    attendance_date,
    check_in,
    check_out
):

    start = datetime.combine(attendance_date, check_in)
    end = datetime.combine(attendance_date, check_out)

    if end <= start:
        return False, "Check-out must be later than check-in."

    hours = (end - start).total_seconds() / 3600

    # Standard working hours: 8 hours per day
    overtime = max(0, hours - 8)

    connection = get_connection()

    existing = connection.execute("""
        SELECT attendance_id
        FROM attendance
        WHERE staff_id = ?
        AND attendance_date = ?
    """, (
        staff_id,
        attendance_date.isoformat()
    )).fetchone()

    if existing:
        connection.close()
        return False, "Attendance already exists for this employee and date."

    connection.execute("""
        INSERT INTO attendance (
            staff_id,
            attendance_date,
            check_in,
            check_out,
            hours_worked,
            overtime_hours
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        staff_id,
        attendance_date.isoformat(),
        check_in.strftime("%H:%M"),
        check_out.strftime("%H:%M"),
        round(hours, 2),
        round(overtime, 2)
    ))

    connection.commit()
    connection.close()

    return True, "Attendance saved successfully!"


# ==================================================
# GET ATTENDANCE
# ==================================================

def get_attendance(selected_date=None):

    connection = get_connection()

    if selected_date:

        records = connection.execute("""
            SELECT
                a.attendance_id,
                s.staff_name,
                s.job_role,
                a.attendance_date,
                a.check_in,
                a.check_out,
                a.hours_worked,
                a.overtime_hours,
                s.hourly_wage
            FROM attendance a
            JOIN staff s ON a.staff_id = s.staff_id
            WHERE a.attendance_date = ?
            ORDER BY s.staff_name
        """, (selected_date.isoformat(),)).fetchall()

    else:

        records = connection.execute("""
            SELECT
                a.attendance_id,
                s.staff_name,
                s.job_role,
                a.attendance_date,
                a.check_in,
                a.check_out,
                a.hours_worked,
                a.overtime_hours,
                s.hourly_wage
            FROM attendance a
            JOIN staff s ON a.staff_id = s.staff_id
            ORDER BY a.attendance_date DESC
        """).fetchall()

    connection.close()
    return records


# ==================================================
# WAGE HISTORY
# ==================================================

def get_wage_history(staff_id):

    connection = get_connection()

    records = connection.execute("""
        SELECT hourly_wage, effective_date, notes
        FROM staff_wage_history
        WHERE staff_id = ?
        ORDER BY effective_date DESC, history_id DESC
    """, (staff_id,)).fetchall()

    connection.close()
    return records


# ==================================================
# EMPLOYEE DASHBOARD
# ==================================================

def show_employee_dashboard():

    employees = get_employees()
    active_employees = [e for e in employees if e[4] == 1]

    today_records = get_attendance(date.today())

    total_hours = sum(
        float(record[6] or 0)
        for record in today_records
    )

    total_overtime = sum(
        float(record[7] or 0)
        for record in today_records
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Employees", len(employees))
    col2.metric("Active Employees", len(active_employees))
    col3.metric("Present Today", len(today_records))
    col4.metric("Today's Hours", f"{total_hours:.2f}")

    st.divider()

    st.subheader("Today's Attendance")

    if today_records:

        st.dataframe(
            [
                {
                    "Employee": r[1],
                    "Role": r[2],
                    "Check In": r[4],
                    "Check Out": r[5],
                    "Hours": r[6],
                    "Overtime": r[7]
                }
                for r in today_records
            ],
            use_container_width=True
        )

        st.info(
            f"Total overtime recorded today: {total_overtime:.2f} hours"
        )

    else:
        st.info("No attendance recorded today.")


# ==================================================
# EMPLOYEE MANAGEMENT PAGE
# ==================================================

def show_employee_records():

    st.subheader("Add New Employee")

    with st.form("add_employee_form"):

        name = st.text_input("Employee Name")

        role = st.selectbox(
            "Job Role",
            [
                "Cook",
                "Assistant Cook",
                "Cashier",
                "Server",
                "Cleaning Staff",
                "Store Manager",
                "Other"
            ]
        )

        wage = st.number_input(
            "Hourly Wage (₹)",
            min_value=0.0,
            value=50.0,
            step=5.0
        )

        submitted = st.form_submit_button("Add Employee")

        if submitted:

            if not name.strip():
                st.error("Please enter the employee name.")

            elif wage <= 0:
                st.error("Hourly wage must be greater than zero.")

            else:

                try:
                    add_employee(name.strip(), role, wage)
                    st.success("Employee added successfully!")
                    st.rerun()

                except sqlite3.Error as error:
                    st.error(f"Database error: {error}")

    st.divider()

    st.subheader("Employee Records")

    employees = get_employees()

    if not employees:
        st.info("No employees added yet.")
        return

    st.dataframe(
        [
            {
                "ID": e[0],
                "Name": e[1],
                "Role": e[2],
                "Hourly Wage": f"₹{e[3]:.2f}",
                "Status": "Active" if e[4] else "Inactive"
            }
            for e in employees
        ],
        use_container_width=True
    )

    st.divider()

    st.subheader("Edit Employee Details")

    employee_options = {
        f"{e[1]} (ID: {e[0]})": e
        for e in employees
    }

    selected_label = st.selectbox(
        "Select Employee",
        list(employee_options.keys())
    )

    selected = employee_options[selected_label]

    staff_id = selected[0]

    with st.form("edit_employee_form"):

        edit_name = st.text_input(
            "Employee Name",
            value=selected[1]
        )

        roles = [
            "Cook",
            "Assistant Cook",
            "Cashier",
            "Server",
            "Cleaning Staff",
            "Store Manager",
            "Other"
        ]

        edit_role = st.selectbox(
            "Job Role",
            roles,
            index=(
                roles.index(selected[2])
                if selected[2] in roles else 0
            )
        )

        edit_wage = st.number_input(
            "Hourly Wage (₹)",
            min_value=0.0,
            value=float(selected[3]),
            step=5.0
        )

        edit_active = st.checkbox(
            "Employee is Active",
            value=bool(selected[4])
        )

        save = st.form_submit_button("Save Employee Changes")

        if save:

            if not edit_name.strip():
                st.error("Employee name cannot be empty.")

            elif edit_wage <= 0:
                st.error("Hourly wage must be greater than zero.")

            else:

                update_employee(
                    staff_id,
                    edit_name.strip(),
                    edit_role,
                    edit_wage,
                    edit_active
                )

                st.success("Employee details updated!")
                st.rerun()

    st.divider()

    st.subheader("Employee Wage History")

    history = get_wage_history(staff_id)

    if history:

        st.dataframe(
            [
                {
                    "Hourly Wage": f"₹{r[0]:.2f}",
                    "Effective Date": r[1],
                    "Notes": r[2]
                }
                for r in history
            ],
            use_container_width=True
        )

    else:
        st.info("No wage history available.")


# ==================================================
# ATTENDANCE MANAGEMENT PAGE
# ==================================================

def show_attendance_page():

    st.subheader("Record Employee Attendance")

    employees = get_employees(active_only=True)

    if not employees:
        st.warning("Add an active employee before recording attendance.")
        return

    employee_options = {
        f"{e[1]} - {e[2]} (ID: {e[0]})": e[0]
        for e in employees
    }

    with st.form("attendance_form"):

        selected_employee = st.selectbox(
            "Select Employee",
            list(employee_options.keys())
        )

        attendance_date = st.date_input(
            "Attendance Date",
            value=date.today()
        )

        col1, col2 = st.columns(2)

        with col1:
            check_in = st.time_input(
                "Check In",
                value=time(9, 0)
            )

        with col2:
            check_out = st.time_input(
                "Check Out",
                value=time(17, 0)
            )

        submitted = st.form_submit_button("Save Attendance")

        if submitted:

            success, message = save_attendance(
                employee_options[selected_employee],
                attendance_date,
                check_in,
                check_out
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()

    st.subheader("Attendance Report")

    report_date = st.date_input(
        "Choose Report Date",
        value=date.today(),
        key="attendance_report_date"
    )

    records = get_attendance(report_date)

    if records:

        st.dataframe(
            [
                {
                    "Employee": r[1],
                    "Role": r[2],
                    "Date": r[3],
                    "Check In": r[4],
                    "Check Out": r[5],
                    "Hours Worked": r[6],
                    "Overtime Hours": r[7]
                }
                for r in records
            ],
            use_container_width=True
        )

    else:
        st.info("No attendance records found for this date.")


# ==================================================
# SALARY AND WAGE REPORT
# ==================================================

def show_salary_report():

    st.subheader("Employee Wage Report")

    employees = get_employees(active_only=True)

    if not employees:
        st.info("No active employees found.")
        return

    report_date = st.date_input(
        "Select Attendance Date",
        value=date.today(),
        key="salary_report_date"
    )

    records = get_attendance(report_date)

    if not records:
        st.info("No attendance records available for this date.")
        return

    total_salary = 0
    total_overtime = 0

    report = []

    for r in records:

        hours = float(r[6] or 0)
        overtime = float(r[7] or 0)
        hourly_wage = float(r[8] or 0)

        # All recorded hours are paid at the normal hourly rate.
        daily_wage = hours * hourly_wage

        total_salary += daily_wage
        total_overtime += overtime

        report.append({
            "Employee": r[1],
            "Hours Worked": hours,
            "Overtime Hours": overtime,
            "Hourly Wage": f"₹{hourly_wage:.2f}",
            "Estimated Daily Wage": f"₹{daily_wage:.2f}"
        })

    st.dataframe(
        report,
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Estimated Daily Wages",
        f"₹{total_salary:.2f}"
    )

    col2.metric(
        "Total Overtime Hours",
        f"{total_overtime:.2f}"
    )

    st.caption(
        "This is an estimated wage report based on recorded attendance. "
        "Overtime is included at the normal hourly rate. "
        "Actual payroll may include additional allowances or deductions."
    )


# ==================================================
# MAIN EMPLOYEE MANAGEMENT PAGE
# ==================================================

def show_employee_page():

    initialize_employee_history()

    st.title("Employee Management")

    st.write(
        "Manage employee records, attendance, working hours and wages."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Dashboard",
        "Employee Records",
        "Attendance",
        "Wage Report"
    ])

    with tab1:
        show_employee_dashboard()

    with tab2:
        show_employee_records()

    with tab3:
        show_attendance_page()

    with tab4:
        show_salary_report()
