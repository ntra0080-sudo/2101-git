# FrontEnd/student_home.py
import customtkinter as ctk
from typing import Callable, Dict, Any
from .course_page import mount_course_page  # same folder import (FrontEnd)

COLORS = {
    "primary": "#1E88E5", "primary_dark": "#1565C0", "accent": "#29B6F6",
    "card_bg": "#FFFFFF", "text_primary": "#212121", "text_secondary": "#757575",
    "success": "#16a34a", "muted": "#9CA3AF"
}

SAMPLE_COURSES = [
    {"title": "Specialist Mathematics 3/4",
     "desc": "Calculus and advanced mathematical concepts",
     "weeks": 12, "joined": "27/02/2025", "instructor": "Dr. Patel",
     "status": "Active", "progress": 1.0},
    {"title": "Chemistry 3/4",
     "desc": "Foundations of chemical reactions and lab skills",
     "weeks": 12, "joined": "27/02/2025", "instructor": "Ms. Lee",
     "status": "Active", "progress": 0.6},
]

def _clear_root(root: ctk.CTk) -> None:
    for child in root.winfo_children():
        child.destroy()

def mount_student_home(root: ctk.CTk, user_name: str, on_logout: Callable[[], None] | None = None) -> None:
    """
    Mount the student home screen into the existing root window.
    Do NOT create another Tk() here.
    """
    _clear_root(root)
    root.title("Student Home")

    container = ctk.CTkFrame(root, fg_color="white", corner_radius=12)
    container.pack(fill="both", expand=True, padx=20, pady=20)

    header = ctk.CTkFrame(container, fg_color="white")
    header.pack(fill="x", pady=(0, 12))

    title = ctk.CTkLabel(header, text=f"Welcome, {user_name}", text_color=COLORS["text_primary"], font=("Segoe UI", 24, "bold"))
    title.pack(side="left")

    if on_logout:
        logout_btn = ctk.CTkButton(header, text="Log out", fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
                                   command=on_logout)
        logout_btn.pack(side="right")

    # Courses list
    list_frame = ctk.CTkFrame(container, fg_color="white")
    list_frame.pack(fill="both", expand=True)

    for info in SAMPLE_COURSES:
        card = ctk.CTkFrame(list_frame, fg_color="#F7F9FC", corner_radius=12)
        card.pack(fill="x", padx=4, pady=6)

        title = ctk.CTkLabel(card, text=info["title"], font=("Segoe UI", 18, "bold"),
                             text_color=COLORS["text_primary"])
        title.pack(anchor="w", padx=12, pady=(10, 0))

        sub = ctk.CTkLabel(card,
                           text=f"{info['desc']}\nInstructor: {info.get('instructor') or '?'}  •  Weeks: {info['weeks']}  •  Joined: {info['joined']}",
                           font=("Segoe UI", 12), text_color=COLORS["text_secondary"], justify="left")
        sub.pack(anchor="w", padx=12, pady=6)

        open_btn = ctk.CTkButton(card, text="Open course",
                                 fg_color=COLORS["accent"],
                                 command=lambda c=info: mount_course_page(
                                     root,
                                     course_info=c,
                                     on_back=lambda: mount_student_home(root, user_name, on_logout)
                                 ))
        open_btn.pack(anchor="e", padx=12, pady=(0, 12))
