
import sqlite3
from getpass import getpass

from database import DB_PATH
from auth import hash_password


def create_admin():

    print("\n===== FOODWISE AI ADMIN REGISTRATION =====\n")

    full_name = input("Enter administrator name: ").strip()
    email = input("Enter administrator email: ").strip().lower()

    password = getpass("Create administrator password: ")
    confirm_password = getpass("Confirm password: ")

    if not full_name or not email or not password:
        print("\nAll fields are required.")
        return

    if "@" not in email:
        print("\nPlease enter a valid email address.")
        return

    if len(password) < 8:
        print("\nPassword must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("\nPasswords do not match.")
        return

    connection = sqlite3.connect(DB_PATH)

    try:

        password_hash = hash_password(password)

        connection.execute("""
            INSERT INTO users (
                full_name,
                email,
                password_hash,
                role
            )
            VALUES (?, ?, ?, 'admin')
        """, (
            full_name,
            email,
            password_hash
        ))

        connection.commit()

        print("\nAdministrator account created successfully!")
        print("Email:", email)
        print("Role: admin")

    except sqlite3.IntegrityError:

        print("\nThis email is already registered.")

    finally:

        connection.close()


if __name__ == "__main__":
    create_admin()
