
import sqlite3
import hashlib
import secrets

from database import DB_PATH


# Securely convert password into a stored hash
def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    )

    return salt + ":" + password_hash.hex()


# Check whether entered password is correct
def verify_password(password, stored_hash):

    try:
        salt, original_hash = stored_hash.split(":")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            200000
        )

        return secrets.compare_digest(
            new_hash.hex(),
            original_hash
        )

    except (ValueError, TypeError):
        return False


# Register a new student
def register_student(full_name, email, password):

    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or not email or not password:
        return False, "All fields are required."

    if "@" not in email or "." not in email:
        return False, "Enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash = hash_password(password)

    try:
        connection = sqlite3.connect(DB_PATH)

        connection.execute("""
            INSERT INTO users
            (full_name, email, password_hash, role)
            VALUES (?, ?, ?, 'student')
        """, (full_name, email, password_hash))

        connection.commit()
        connection.close()

        return True, "Registration successful!"

    except sqlite3.IntegrityError:
        return False, "This email is already registered."

    except sqlite3.Error:
        return False, "Database error. Please try again."


# Verify user login
def login_user(email, password):

    email = email.strip().lower()

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.execute("""
        SELECT user_id, full_name, email, password_hash, role
        FROM users
        WHERE email = ?
    """, (email,))

    user = cursor.fetchone()
    connection.close()

    if user is None:
        return None

    if verify_password(password, user[3]):
        return {
            "user_id": user[0],
            "full_name": user[1],
            "email": user[2],
            "role": user[4]
        }

    return None
