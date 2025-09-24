import tkinter as tk
from tkinter import *

from PIL import Image, ImageTk



from BackEnd.RegisterHandle import RegisterHandle
from BackEnd.ForgotPassHandle import ForgotPassSave


def studentRegisterGUI(self):

    for widget in self.winfo_children():
        widget.destroy()

    

    # card frames
        card = tk.Frame(self, bg="white", bd=1, relief="solid")
        card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=800)

        card.grid_rowconfigure(99, weight=1)  # spacer row
        card.grid_columnconfigure(0, weight=1)
        # title
        title_label = tk.Label(card, text="Student Register", font=("Helvetica", 20, "bold"), fg="#4A57C4", bg="white", justify="center")
        title_label.pack(pady=(30, 20))

        # divider
        divider = tk.Frame(card, bg="black", height=1, width=280)
        divider.pack(pady=(0, 30))

        # button style (only valid options for tk.Button)
        button_style = {"font": ("Helvetica", 12, "bold"), "relief": "raised", "bd": 2}
      

        name_label = tk.Label(card, text="Name", bg="white",  **button_style) 
        name_label.pack(pady=10, ipadx=50, ipady=5)

        name_entry = tk.Entry(card, text="Name", bg="white",  **button_style) 
        name_entry.pack(pady=10, ipadx=50, ipady=5)

        email_label = tk.Label(card, text="Email", bg="#3D5AFE", fg="white", **button_style) 
        email_label.pack(pady=10, ipadx=50, ipady=5)
  
        email_entry = tk.Entry(card, text="Email", bg="#3D5AFE", fg="white", **button_style) 
        email_entry.pack(pady=10, ipadx=50, ipady=5)

        password_var = tk.StringVar()
        password_label = tk.Label(card, text="Password", bg="#3D5AFE", fg="white", **button_style)
        password_label.pack(pady=10, ipadx=50, ipady=5)

        password_entry = tk.Entry(card, textvariable=password_var, show="•", bg="#3D5AFE", fg="white", **button_style)
        password_entry.pack(pady=(0, 6), ipadx=50, ipady=5)

        forgot_password_label=tk.Label(card,text="Set a question in case you forget your password")
        forgot_password_label.pack(pady=(0, 6), ipadx=50, ipady=5)

        question_label=tk.Label(card,text="Question:")
        question_label.pack(pady=(0, 6), ipadx=50, ipady=5)

        question_entry=tk.Entry(card,text="Question:")
        question_entry.pack(pady=(0, 6), ipadx=50, ipady=5)

        answer_label=tk.Label(card,text="Answer:")
        answer_label.pack(pady=(0, 6), ipadx=50, ipady=5)

        answer_entry=tk.Entry(card,text="Answer:")
        answer_entry.pack(pady=(0, 6), ipadx=50, ipady=5)
        register_button = tk.Button(card, 
                                    text="Register", 
                                    bg="#3D5AFE", 
                                    fg="white", **button_style,
                                    command=lambda:(RegisterHandle(email_entry.get(),password_entry.get(),name_entry.get()),
                                                    ForgotPassSave(question_entry.get(),answer_entry.get())))
        register_button.pack(pady=10, ipadx=50, ipady=5)





        # back_button=Button(card,text="Back",command=lambda:)
        # back_button.pack(pady=10, ipadx=50, ipady=5)

