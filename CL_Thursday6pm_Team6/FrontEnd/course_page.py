# FrontEnd/course_page.py
import customtkinter as ctk
from typing import Callable, Dict, Any

COLORS = {
    "primary": "#1E88E5", "primary_dark": "#1565C0", "accent": "#29B6F6",
    "card_bg": "#FFFFFF", "text_primary": "#212121", "text_secondary": "#757575",
    "success": "#16a34a", "muted": "#9CA3AF"
}

def _clear_root(root: ctk.CTk) -> None:
    for child in root.winfo_children():
        child.destroy()

def mount_course_page(root: ctk.CTk, course_info: Dict[str, Any], on_back: Callable[[], None]) -> None:
    """
    Simple course page with a back button to student home.
    """
    _clear_root(root)
    root.title(f"Course • {course_info.get('title', 'Course')}")

    container = ctk.CTkFrame(root, fg_color="white", corner_radius=12)
    container.pack(fill="both", expand=True, padx=20, pady=20)

    header = ctk.CTkFrame(container, fg_color="white")
    header.pack(fill="x")

    back_btn = ctk.CTkButton(header, text="← Back", fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
                             command=on_back, width=90)
    back_btn.pack(side="left")

    title = ctk.CTkLabel(header, text=course_info.get("title", "Course"),
                         text_color=COLORS["text_primary"], font=("Segoe UI", 24, "bold"))
    title.pack(side="left", padx=12)

    body = ctk.CTkFrame(container, fg_color="#F7F9FC", corner_radius=12)
    body.pack(fill="both", expand=True, pady=16)

    meta = ctk.CTkLabel(body,
                        text=(f"Status: {course_info.get('status','?')}  •  "
                              f"Weeks: {course_info.get('weeks','?')}  •  "
                              f"Instructor: {course_info.get('instructor') or '?'}"),
                        font=("Segoe UI", 13), text_color=COLORS["text_secondary"])
    meta.pack(anchor="w", padx=16, pady=(16, 8))

    desc = ctk.CTkLabel(body, text=course_info.get("desc", ""), justify="left",
                        font=("Segoe UI", 14), text_color=COLORS["text_primary"])
    desc.pack(anchor="w", padx=16, pady=(0, 16))
