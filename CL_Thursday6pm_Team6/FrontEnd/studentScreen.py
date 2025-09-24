# student_home.py
import customtkinter as ctk
from course_page import mount_course_page  # ⬅️ NEW: navigate to the course page

COLORS = {
    "primary": "#1E88E5", "primary_dark": "#1565C0", "accent": "#29B6F6",
    "card_bg": "#FFFFFF", "text_primary": "#212121", "text_secondary": "#757575",
    "success": "#16a34a", "muted": "#9CA3AF"
}

SAMPLE_COURSES = [
    {"title":"Specialist Mathematics 3/4","desc":"Calculus and advanced mathematical concepts",
     "weeks":12,"joined":"27/02/2025","instructor":None,"status":"Active","progress":1.0},
    {"title":"Chemistry 3/4","desc":"Introduction to biological sciences and laboratory work",
     "weeks":12,"joined":"27/02/2025","instructor":None,"status":"Active","progress":1.0},
    {"title":"Humanities 3/4","desc":"Comprehensive world history from ancient to modern times",
     "weeks":12,"joined":"27/02/2025","instructor":None,"status":"Active","progress":0.92},
]

AVAILABLE_COURSES = [
    "Biology 3/4", "Studio Art 3/4", "Media 3/4", "Physics 3/4", "Psychology 3/4"
]

def studentScreen(self):
    for widget in self.winfo_children():
        widget.destroy()
    
    # top bar
        topbar = ctk.CTkFrame(self, fg_color="transparent")
        topbar.pack(fill="x", padx=20, pady=(16, 0))
        ctk.CTkButton(
            topbar, text="Student Profile", width=140, height=36,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
        ).pack(side="left")

        right = ctk.CTkFrame(topbar, fg_color="transparent")
        right.pack(side="right")

        ctk.CTkLabel(right, text=f"{self.username}@student.monash.edu",
                     text_color=COLORS["text_secondary"]).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(right, text="Student", corner_radius=999, padx=10, pady=6,
                     fg_color="#E8EAF6", text_color=COLORS["primary"]).pack(side="left", padx=(0,8))

        # 🔹 Logout button
        ctk.CTkButton(right, text="Logout", width=80, fg_color="red",
                      hover_color="#B71C1C", command=self.on_logout).pack(side="left")

        # header
        header = ctk.CTkFrame(self, fg_color=COLORS["primary"])
        header.pack(fill="x", padx=20, pady=16)
        ctk.CTkLabel(header, text="Courses", text_color="white",
                     font=ctk.CTkFont(size=24, weight="bold")).pack(side="left", padx=16, pady=14)
        ctk.CTkLabel(header, text="YOUR ENROLLED COURSES AND LEARNING PROGRESS",
                     text_color="#E3F2FD").pack(side="left", padx=(6, 0))
        ctk.CTkButton(header, text="＋  Select Courses", height=38, fg_color="white",
                      text_color=COLORS["primary"], hover_color="#EEF2FF",
                      command=self._open_course_selector).pack(side="right", padx=16, pady=10)

        # grid container
        self.grid_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        for col in range(3): self.grid_frame.grid_columnconfigure(col, weight=1, uniform="coursecols")
        self._render_courses()

    def _render_courses(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        r = c = 0
        for info in self.enrolled:
            self._add_card(self.grid_frame, info).grid(row=r, column=c, padx=12, pady=12, sticky="nsew")
            c = (c + 1) % 3
            if c == 0: r += 1

    def _add_card(self, parent, info):
        card = ctk.CTkFrame(
            parent,
            corner_radius=14,
            fg_color=COLORS["card_bg"],
            border_color="#D1D5DB",  # light grey border
            border_width=2
        )
        inner = ctk.CTkFrame(card, fg_color="transparent"); inner.pack(fill="both", expand=True, padx=16, pady=14)

        ctk.CTkLabel(inner, text=info["title"], text_color=COLORS["text_primary"],
                     font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, sticky="w")
        is_active = info["status"] == "Active"
        ctk.CTkLabel(inner, text=info["status"], corner_radius=999,
                     fg_color="#E8F5E9" if is_active else "#F3F4F6",
                     text_color=COLORS["success"] if is_active else COLORS["muted"],
                     padx=10, pady=4).grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(inner, text=info.get("desc",""), wraplength=420,
                     text_color=COLORS["text_secondary"], justify="left").grid(row=1, column=0, columnspan=2, sticky="w", pady=(2,8))

        meta = ctk.CTkFrame(inner, fg_color="transparent"); meta.grid(row=2, column=0, columnspan=2, sticky="we", pady=(0,6))
        ctk.CTkLabel(meta, text=f"⏱  {info['weeks']} weeks").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(meta, text=f"📅  Date joined: {info['joined']}" if info["joined"] else "📅  Not enrolled").grid(row=1, column=0, sticky="w", pady=(2,0))
        ctk.CTkLabel(meta, text=f"👩‍🏫  Instructor: {info['instructor'] or '?'}").grid(row=2, column=0, sticky="w", pady=(2,4))

        bar = ctk.CTkProgressBar(inner); bar.set(info["progress"])
        bar.grid(row=3, column=0, columnspan=2, sticky="we", pady=(6,2))
        ctk.CTkLabel(inner, text=f"{int(round(info['progress']*100))}% complete",
                     text_color=COLORS["text_secondary"]).grid(row=4, column=1, sticky="e")

        # 🔹 Open -> course page (lessons list)
        ctk.CTkButton(inner, text="Open", height=34,
                      fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
                      command=lambda: mount_course_page(self.app, self.username, info, on_back=self._back_to_courses, on_logout=self.on_logout)
                      ).grid(row=5, column=0, sticky="w", pady=(8,0))
        return card

    def _back_to_courses(self):
        # simply rebuild the page (acts as navigation target for CoursePage "Back")
        for w in self.app.container.winfo_children(): w.destroy()
        page = StudentHome(self.app.container, self.app, self.username, on_logout=self.on_logout)
        page.place(relx=0, rely=0, relwidth=1, relheight=1)

    # 🔹 Course selector popup
    def _open_course_selector(self):
        popup = ctk.CTkToplevel(self)
        popup.title("Select Courses")
        popup.geometry("400x400")
        selected = {}

        for course in AVAILABLE_COURSES:
            var = ctk.BooleanVar()
            chk = ctk.CTkCheckBox(popup, text=course, variable=var)
            chk.pack(anchor="w", pady=4, padx=20)
            selected[course] = var

        def confirm():
            for name, var in selected.items():
                if var.get():
                    self.enrolled.append({"title":name, "desc":"(Newly added course)",
                                          "weeks":12,"joined":"18/09/2025",
                                          "instructor":None,"status":"Active","progress":0.0})
            self._render_courses()
            popup.destroy()

        ctk.CTkButton(popup, text="Add Selected Courses", fg_color=COLORS["primary"],
                      hover_color=COLORS["primary_dark"], command=confirm).pack(pady=12)