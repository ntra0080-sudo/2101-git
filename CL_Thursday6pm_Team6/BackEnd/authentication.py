from FrontEnd.student_home import mount_student_home




from pathlib import Path
DATA = Path(__file__).resolve().parents[1] / "DATABASE" / "database.txt"

info = open(DATA, "r", encoding="utf-8")
info=info.readlines()
email=[]
password=[]
role=[]
print("test")
for line in info:
    line = line.strip().split(",")
    while not (line == [""]):
        print(line)
        print("test2")
        email.append(line[0].strip())
        password.append(line[1].strip())
        role.append(line[2].strip())
        break
print (email)
print(password)
print(role)

def Authentication(self,emailInput, passwordInput):

    for check in range(len(email)):

        if emailInput not in email and passwordInput not in password:
            import tkinter.messagebox as mbox
            mbox.showerror("Login failed", "Email or password is incorrect.")
            break
        if emailInput == email[check] and passwordInput==password[check]:
            if role[check]=="student":
                mount_student_home(self,getName(email[check])) 
            elif role[check]=="admin":
                #Admin screen here
                continue
            else:
                print("lmao")
                #Instructor screen here

        else:
            continue

    
def getName(email):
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

    for check in range(len(gmail)):
        if email==gmail[check]:
            return name_student[check]
        else:
            continue        