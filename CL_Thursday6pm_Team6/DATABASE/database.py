# # DATABASE/database.py
# import os, re

# # --- Force PyMySQL even if DATABASE_URL says mysql:// or mysql+mysqldb:// ---
# import pymysql
# pymysql.install_as_MySQLdb()  # makes "MySQLdb" import resolve to PyMySQL

# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker, declarative_base

# # MySQL credentials
# DB_USER = "root"         
# DB_PASSWORD = "Malvern.p.s.2017"     
# DB_HOST = "localhost"
# DB_NAME = "lms_db"

# # SQLAlchemy database URL
# DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"

# # Create engine
# engine = create_engine(DATABASE_URL, echo=True)

# # Session class
# SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

# # Base class for models
# Base = declarative_base()


# DATABASE/database.py
import os, re
import pymysql; pymysql.install_as_MySQLdb()

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

Base = declarative_base()

def _make_engine(url: str):
    return create_engine(url, echo=True, pool_pre_ping=True, future=True)

# Prefer MySQL via env, normalize to pymysql
mysql_url = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@127.0.0.1:3306/lms_db?charset=utf8mb4")
mysql_url = re.sub(r"^mysql(\+mysqldb)?://", "mysql+pymysql://", mysql_url)

engine = None
try:
    engine = _make_engine(mysql_url)
    # test a lightweight connection
    with engine.connect() as conn:
        conn.exec_driver_sql("SELECT 1")
    print("SQLAlchemy dialect:", engine.dialect.name, "| driver:", engine.dialect.driver)
except Exception as e:
    print("MySQL not available -> falling back to SQLite. Reason:", e)
    sqlite_url = "sqlite:///lms_dev.db"
    engine = _make_engine(sqlite_url)
    print("SQLAlchemy dialect:", engine.dialect.name, "| driver:", engine.dialect.driver)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, future=True)
