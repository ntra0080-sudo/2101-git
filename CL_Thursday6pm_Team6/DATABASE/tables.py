from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from database import engine, Base
import schematics 
from DATABASE.database import engine, Base, SessionLocal
import DATABASE.schematics as models 
# Create all tables in the database to test
Base.metadata.create_all(bind=engine)
print("Tables created successfully!")

# 2) Seed a default role + user (idempotent)
def seed_default_user():
    db = SessionLocal()
    try:
        # Ensure a Student role exists
        role = db.query(models.Role).filter_by(title="Student").first()
        if not role:
            role = models.Role(title="Student")
            db.add(role)
            db.commit()
            db.refresh(role)

        # Ensure a test user exists
        email = "test@example.com"
        user = db.query(models.User).filter_by(email=email).first()
        if not user:
            user = models.User(
                name="Test User",
                username="testuser",
                email=email,
                role=role,
            )
            user.set_password("Passw0rd!")  # <- test password
            db.add(user)
            db.commit()
            print("Seeded test user:", email, "/ Passw0rd!")
        else:
            print("Test user already present:", email)
    finally:
        db.close()

if __name__ == "__main__":
    seed_default_user()