import pytest
from datetime import datetime
from DATABASE.schematics import User, Role, Course, Assessment, Grade, Classroom, Colourblind
from DATABASE.database import Base, engine, sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Fixture for creating an in-memory SQLite engine
@pytest.fixture(scope="session")
def engine():
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)

# Fixture for sessionmaker
@pytest.fixture(scope="session")
def Session(engine):
    return sessionmaker(bind=engine)

# Fixture for a database session (transactional)
@pytest.fixture
def db_session(Session):
    session = Session()
    yield session
    session.rollback()
    session.close()
@pytest.fixture(scope="session")
def default_roles(db_session):
    # Create roles once for all tests
    student = Role(title="Student")
    teacher = Role(title="Teacher")
    db_session.add_all([student, teacher])
    db_session.commit()
    return {"Student": student, "Teacher": teacher}

@pytest.fixture
def default_users(db_session, default_roles):
    # Create a teacher and a student
    teacher_user = User(name="Prof X", username="prof_x", role=default_roles["Teacher"])
    student_user = User(name="Alice", username="alice", role=default_roles["Student"])
    db_session.add_all([teacher_user, student_user])
    db_session.commit()
    return {"teacher": teacher_user, "student": student_user}

def test_user_creation(db_session, default_users):
    fetched = db_session.query(User).filter_by(username="alice").first()
    assert fetched is not None
    assert fetched.role.title == "Student"
    assert fetched.colourblind_mode == Colourblind.none

def test_enum_defaults(db_session, default_users):
    course = Course(title="Math 101", director=default_users["teacher"])
    db_session.add(course)
    db_session.commit()
    fetched = db_session.query(Course).filter_by(title="Math 101").first()
    assert fetched.director.username == "prof_x"

def test_many_to_many_user_course(db_session, default_users):
    course = Course(title="Science 101", director=default_users["teacher"])
    db_session.add(course)
    db_session.commit()
    default_users["student"].courses_enrolled.append(course)
    db_session.commit()
    assert course in default_users["student"].courses_enrolled

def test_lesson_creator_relationship(db_session, default_users):
    course = Course(title="History 101", director=default_users["teacher"])
    db_session.add(course)
    db_session.commit()
    assessment = Assessment(title="Quiz 1", description="First quiz", course=course)
    db_session.add(assessment)
    db_session.commit()
    assert assessment.course.title == "History 101"

def test_progress_tracking(db_session, default_users):
    user = default_users["student"]
    course = Course(title="English 101", director=default_users["teacher"])
    db_session.add(course)
    db_session.commit()
    user.courses_enrolled.append(course)
    db_session.commit()
    assert course in user.courses_enrolled

def test_grade_linking(db_session, default_users):
    course = Course(title="Physics 101", director=default_users["teacher"])
    db_session.add(course)
    db_session.commit()
    assessment = Assessment(title="Lab 1", description="First lab", course=course)
    db_session.add(assessment)
    db_session.commit()
    grade = Grade(value=95, assessment=assessment, student=default_users["student"])
    db_session.add(grade)
    db_session.commit()
    fetched_grade = db_session.query(Grade).first()
    assert fetched_grade.value == 95
    assert fetched_grade.student.username == "alice"

def test_classroom_creation(db_session):
    room = Classroom(name="Room A")  # Only valid keyword
    db_session.add(room)
    db_session.commit()
    fetched = db_session.query(Classroom).filter_by(name="Room A").first()
    assert fetched is not None