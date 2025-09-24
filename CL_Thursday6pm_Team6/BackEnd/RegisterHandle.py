

def RegisterHandle(email,password,name):
    from pathlib import Path
    DATA = Path(__file__).resolve().parents[1] / "DATABASE" / "database.txt"
    with open(DATA,"a") as info:
        info.write(f"{email},{password},student\n")

    from pathlib import Path
    DATA2 = Path(__file__).resolve().parents[1] / "DATABASE" / "studentDatabase.txt"
    with open(DATA2,"a") as info:
        info.write(f"\n{email},{password},{name},")

