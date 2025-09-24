# front3.py - currenly using 
# Unified role selector -> login flow with gradient background and theme colors

import customtkinter as ctk
import hashlib
import sqlite3
import customtkinter as ctk
from PIL import Image, ImageTk
from student_home import mount_student_home
import os

# Load gradient image
BACKGROUND_PATH = os.path.join(os.path.dirname(__file__), "lms_gradient_background.png")

# at the top of front3.py, add:



# ------------------------------------------------------------
# Color palette
# ------------------------------------------------------------
COLORS = {
    "primary": "#1E88E5",       # blue
    "primary_dark": "#1565C0",
    "accent": "#29B6F6",        # light blue
    "bg_light": "#F5F7FA",
    "bg_dark": "#0D1117",
    "card_bg": "#FFFFFF",
    "text_primary": "#212121",
    "text_secondary": "#757575",
}


# ------------------------------------------------------------
# Gradient Frame
# ------------------------------------------------------------
class GradientFrame(ctk.CTkCanvas):
    def __init__(self, master, color1, color2, **kwargs):
        super().__init__(master, **kwargs, highlightthickness=0)
        self.color1 = color1
        self.color2 = color2
        self.bind("<Configure>", self._draw_gradient)

    def _draw_gradient(self, event=None):
        """Redraw gradient when resized."""
        self.delete("gradient")
        width = self.winfo_width()
        height = self.winfo_height()

        limit = height
        (r1, g1, b1) = self.winfo_rgb(self.color1)
        (r2, g2, b2) = self.winfo_rgb(self.color2)
        r_ratio = float(r2 - r1) / limit
        g_ratio = float(g2 - g1) / limit
        b_ratio = float(b2 - b1) / limit

        for i in range(limit):
            nr = int(r1 + (r_ratio * i))
            ng = int(g1 + (g_ratio * i))
            nb = int(b1 + (b_ratio * i))
            color = f"#{nr//256:02x}{ng//256:02x}{nb//256:02x}"
            self.create_line(0, i, width, i, tags=("gradient",), fill=color)

        self.lower("gradient")


# ------------------------------------------------------------
# App
# ------------------------------------------------------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("LMS — Role Selection & Login")
        self.geometry("1024x640")
        self.minsize(900, 560)

        self.current_role = None

        # # 🖼️ Load the gradient image and display it as background
        # image = Image.open(BACKGROUND_PATH)
        # image = image.resize((1024, 640))  # Ensure it matches window size
        # self.bg_image = ImageTk.PhotoImage(image)
        # self.bg_label = ctk.CTkLabel(self, image=self.bg_image, text="")
        # self.bg_label.place(relx=0.5, rely=0.5, anchor="center")

        # Foreground frame on top of image
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)

        self.show_role_selector()
    # --------------------------------------------------------
    def clear_container(self):
        for w in self.container.winfo_children():
            w.destroy()

    # --------------------------------------------------------
    def show_role_selector(self):
        self.clear_container()

        card = ctk.CTkFrame(self.container, width=360, height=460, corner_radius=18, fg_color=COLORS["card_bg"])
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(card, text="Select your role", text_color=COLORS["text_primary"],
                             font=ctk.CTkFont(size=22, weight="bold"))
        title.grid(row=0, column=0, pady=(28, 12))

        subtitle = ctk.CTkLabel(card, text="Choose a role to continue to login.\nYou can change later.",
                                justify="center", text_color=COLORS["text_secondary"])
        subtitle.grid(row=1, column=0, pady=(0, 18))

        # Buttons
        btn_admin = ctk.CTkButton(card, text="Admin", height=44, width=260,
                                  fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
                                  command=lambda: self.open_login("Admin"))
        btn_admin.grid(row=2, column=0, pady=8)

        btn_instructor = ctk.CTkButton(card, text="Instructor", height=44, width=260,
                                       fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
                                       command=lambda: self.open_login("Instructor"))
        btn_instructor.grid(row=3, column=0, pady=8)

        btn_student = ctk.CTkButton(card, text="Student", height=44, width=260,
                                    fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
                                    command=lambda: self.open_login("Student"))
        btn_student.grid(row=4, column=0, pady=8)

    # --------------------------------------------------------
    def open_login(self, role: str):
        self.current_role = role
        self.clear_container()

        card = ctk.CTkFrame(self.container, width=420, height=460, corner_radius=18, fg_color=COLORS["card_bg"])
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(card, text=f"Log in — {role}", text_color=COLORS["text_primary"],
                             font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, pady=(28, 16))

        self.username_entry = ctk.CTkEntry(card, placeholder_text="Email or username", height=40)
        self.username_entry.grid(row=1, column=0, pady=8, padx=20)

        self.password_entry = ctk.CTkEntry(card, placeholder_text="Password", show="•", height=40)
        self.password_entry.grid(row=2, column=0, pady=8, padx=20)

        submit = ctk.CTkButton(card, text="Log in", height=44,
                               fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
                               command=self.handle_login)
        submit.grid(row=3, column=0, pady=20, padx=20)

        back_btn = ctk.CTkButton(card, text="← Back", width=80, fg_color=COLORS["accent"],
                                 command=self.show_role_selector)
        back_btn.grid(row=4, column=0, pady=(0, 16))

        self.status_label = ctk.CTkLabel(card, text="", text_color="red")
        self.status_label.grid(row=5, column=0, pady=(0, 10))

    # --------------------------------------------------------
    def handle_login(self):
        role = self.current_role
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            self.status_label.configure(text="Enter username and password.")
            return

        demo = {
            "Admin": ("admin", "admin"),
            "Instructor": ("instructor", "instructor"),
            "Student": ("student", "student"),
        }
        expected = demo.get(role)
        if expected and (username, password) == expected:
            self.show_home(role, username)
        else:
            self.status_label.configure(text="Invalid credentials.")

    def show_home(self, role, user):
        if role == "Student":
            # Render the full Student dashboard page (from separate file)
            mount_student_home(self, user)
            return

        # Fallback for Admin/Instructor (you can wire their pages later)
        self.clear_container()
        label = ctk.CTkLabel(
            self.container,
            text=f"Welcome {user} ({role}) 🎉",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="white",
        )
        label.place(relx=0.5, rely=0.5, anchor="center")



if __name__ == "__main__":
    app = App()
    app.mainloop()
