import tkinter as tk

def ForgotPassSave(question,answer):
    from pathlib import Path
    DATA = Path(__file__).resolve().parents[1] / "DATABASE" / "studentDatabase.txt"
    with open(DATA,"a") as info:
        info.write(f"{question},{answer}\n")



def ForgotPassNameCHeck(self,name_input):
    from pathlib import Path
    DATA = Path(__file__).resolve().parents[1] / "DATABASE" / "studentDatabase.txt"
    with open(DATA,"r") as info:
        info=info.readlines()

    
    gmail=[]
    password=[]
    name_student=[]
    question=[]
    answer=[]

    for line in info:
        line = line.strip().split(",")
        while not (line == [""]):
            print("test2")
            gmail.append(line[0].strip())
            password.append(line[1].strip())
            name_student.append(line[2].strip())
            question.append(line[3].strip())
            answer.append(line[4].strip())
            break
    
    for check in range(len(name_student)):

        if name_input ==name_student[check]:
            for w in self.winfo_children():
                w.destroy()

            question_label=tk.Label(self,text=question[check])
            question_label.pack()
            ans_entry=tk.Entry(self)
            ans_entry.pack()


            def confirm():
                if answer[check]==ans_entry.get():
                    correct_label=tk.Label(self,text=f"Your password is {password[check]}")
                    correct_label.pack()

            confirm_button=tk.Button(self,text="Confirm",command=lambda:confirm())
            confirm_button.pack()
        else:
            continue
            
              
     
def ForgotPassScreen(self):
    for w in self.winfo_children():
            w.destroy()

    name_label=tk.Label(self,text="What is the name that you registered?")
    name_label.pack()
    name_entry=tk.Entry(self)
    name_entry.pack()

    confirm_button=tk.Button(self,text="Confirm",command=lambda:ForgotPassNameCHeck(self,name_entry.get()))
    confirm_button.pack()



