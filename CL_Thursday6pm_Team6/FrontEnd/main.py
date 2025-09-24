import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path: sys.path.insert(0, ROOT)

import sqlite3

import tkinter as tk
from tkinter import *
from tkinter import messagebox

from DATABASE.database import SessionLocal   # MySQL engine/session
from DATABASE.schematics import User, Role   # your ORM models

# from BackEnd.authentication import adminAuthentication

from studentRegisterUI import studentRegisterGUI
from BackEnd.authentication import Authentication
from BackEnd.ForgotPassHandle import ForgotPassScreen



class App(tk.Tk):

    def __init__(self):
        super().__init__()

        #Take your screen width and height
        global screen_width
        global screen_height
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        self.title("2094 App")
        self.geometry(f"{screen_width}x{screen_height}")


    def main_screen(self):  
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()



        # card frame
        card = tk.Frame(self, bg="white", bd=1, relief="solid")
        card.place(relx=0.5, rely=0.5, anchor="center", width=320, height=600)

        # title
        title_label = tk.Label(card, text="Login", font=("Helvetica", 20, "bold"), fg="#4A57C4", bg="white", justify="center")
        title_label.pack(pady=(30, 20))

        # divider
        divider = tk.Frame(card, bg="black", height=1, width=280)
        divider.pack(pady=(0, 30))

        # button style (only valid options for tk.Button)
        button_style = {"font": ("Helvetica", 12, "bold"), "relief": "raised", "bd": 2}

        # Email label
        email_label = tk.Label(card, text="Email", bg="#3D5AFE", fg="white")        
        email_label.pack(pady=10, ipadx=50, ipady=5)

        #Email entry
        email_entry = tk.Entry(card, text="Email", bg="#3D5AFE", fg="white")        
        email_entry.pack(pady=10, ipadx=50, ipady=5)

        # Password label
        password_label = tk.Label(card, text="Password", bg="#3D5AFE", fg="white")        
        password_label.pack(pady=10, ipadx=50, ipady=5)

        #Password entry
        password_btn_entry = tk.Entry(card, text="Password", bg="#3D5AFE", fg="white")        
        password_btn_entry.pack(pady=10, ipadx=50, ipady=5)

        # Login button
        login_btn = tk.Button(card, text="Login", bg="#3D5AFE", fg="white",
                              command=lambda: Authentication(self,email_entry.get(),password_btn_entry.get()))
        login_btn.pack(pady=8, ipadx=60, ipady=8)        


        #Register button
        register_btn = tk.Button(card, text="Register", bg="#3D5AFE", fg="white", command=lambda:studentRegisterGUI(self))        
        register_btn.pack(pady=10, ipadx=50, ipady=5)

        forgotpass_btn = tk.Button(card, text="Forgot password?", bg="#3D5AFE", fg="white", command=lambda:ForgotPassScreen(self))        
        forgotpass_btn.pack(pady=10, ipadx=50, ipady=5)

    def show_auth_choice(self):
        for w in self.winfo_children():
            w.destroy()

        card = tk.Frame(self, bg="white", bd=1, relief="solid")
        card.place(relx=0.5, rely=0.5, anchor="center", width=320, height=220)

        title = tk.Label(card, text="Welcome", font=("Helvetica", 20, "bold"),
                         fg="#4A57C4", bg="white")
        title.pack(pady=(18, 8))

        divider = tk.Frame(card, bg="#E0E0E0", height=1, width=260)
        divider.pack(pady=(0, 14))

        btn_style = {"font": ("Helvetica", 12, "bold"), "bd": 0}

        login_btn = tk.Button(card, text="Log in", bg="#3D5AFE", fg="white",
                              **btn_style, command=self.main_screen)
        signup_btn = tk.Button(card, text="Sign up", bg="#ECECEC", fg="#111",
                               **btn_style, command=lambda: studentRegisterGUI(self))

        login_btn.pack(pady=(4, 8), ipadx=50, ipady=8)
        signup_btn.pack(pady=0, ipadx=50, ipady=8)

        self.bind("<Return>", lambda _e: login_btn.invoke())
        self.bind("<Escape>", lambda _e: self.destroy())


if __name__ == "__main__":
    app = App()
    app.main_screen()

    app.show_auth_choice()
    app.mainloop()



