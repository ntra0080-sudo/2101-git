import sqlite3
import time
import bcrypt
import tkinter as tk
from tkinter import messagebox

DB_PATH = "users.db"

# ---------- DB + Auth Helpers ----------


def create_user(name: str, email: str, password: str) -> bool:
    email = email.strip().lower()
    name = name.strip()
    if not name:
        raise ValueError("Name is required.")
    if "@" not in email or "." not in email:
        raise ValueError("Please enter a valid email.")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")

    pw_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12))
    with sqlite3.connect(DB_PATH) as conn:
        try:
            conn.execute(
                "INSERT INTO users(name, email, password_hash, created_at) VALUES (?,?,?,?)",
                (name, email, pw_hash, int(time.time())),
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # email already exists
            return False

def authenticate(email: str, password: str):
    email = email.strip().lower()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT id, name, password_hash FROM users WHERE email = ?",
            (email,)
        ).fetchone()
    if not row:
        return None
    uid, name, pw_hash = row
    if bcrypt.checkpw(password.encode("utf-8"), pw_hash):
        return {"id": uid, "name": name, "email": email}
    return None

def on_signup(self,name, email, password):
        # name = self.name_entry.get()
        # email = self.email_entry.get()
        # password = self.password_entry.get()
        try:
            created = create_user(name, email, password)
            if created:
                messagebox.showinfo("Success", "Account created! You can log in now.")
                # Optionally clear fields
                # self.password_entry.delete(0, tk.END)
            else:
                messagebox.showwarning("Duplicate", "Email already exists. Try logging in.")
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error: {e}")

def on_login(self, email, password):
    # email = self.login_email_entry.get()
    # password = self.login_password_entry.get()
    user = authenticate(email, password)
    if user:
        messagebox.showinfo("Welcome", f"Hello {user['name']}!\nEmail: {user['email']}")
        studentProfileScreen(self)

    else:
        messagebox.showerror("Login failed", "Invalid email or password.")



