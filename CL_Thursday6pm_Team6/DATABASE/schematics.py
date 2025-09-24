from sqlalchemy import Table, Column, Integer, String,DateTime,ForeignKey, Enum as SqlEnum, Float
from sqlalchemy.orm import relationship,Mapped,mapped_column, declarative_base
from datetime import datetime
from DATABASE.database import Base
from enum import Enum
import argon2
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, VerifyMismatchError
"""
Enums
"""
#enum definitions for differentiations
class StatusLesson(Enum):
    draft = 'draft' #draft state
    published = 'published' #published state
    archived = 'archived' #archived state
class StatusCourse(Enum):
    active = 'active'#active state
    inactive = 'inactive' #inactive state
class Colourblind(Enum):
    none = 'none'
    protanopia = 'protanopia'
    tritanopia = 'tritanopia'
    deuteranopia = 'deuteranopia'
"""
association tables 
"""
#users and courses
user_course = Table('user_course', #name
                    Base.metadata, #attach to metadata
                    Column('user_id',ForeignKey('users.id'),primary_key=True),#attach user id
                    Column('course_id',ForeignKey('courses.id'), primary_key = True)) #attach course id
#users and classrooms
user_classroom = Table('user_classroom',#name
                    Base.metadata,#attach to metadata
                    Column('user_id',ForeignKey('users.id'),primary_key=True), #attach user id
                    Column('classroom_id',ForeignKey('classrooms.id'), primary_key = True)) # attach classroom id
#users and lessons
user_lesson = Table('user_lesson',#name
                    Base.metadata,#attach to metadata
                    Column('user_id',ForeignKey('users.id'),primary_key=True), #attach user id
                    Column('lesson_id',ForeignKey('lessons.id'), primary_key = True)) #attach lesson id
#courses and classrooms
course_classroom = Table('course_classroom',#name
                    Base.metadata,#attach to metadata
                    Column('course_id',ForeignKey('courses.id'), primary_key = True),#attach course id
                    Column('classroom_id',ForeignKey('classrooms.id'), primary_key = True))#attach classroom id
course_lesson = Table('course_lesson',
                    Base.metadata,
                    Column('course_id',ForeignKey('courses.id'), primary_key = True),
                    Column('lesson_id',ForeignKey('lessons.id'), primary_key = True))
#permissions and roles
permission_role = Table('permission_role',
                    Base.metadata,
                    Column('permission_id',ForeignKey('permissions.id'), primary_key = True),#attach permission
                    Column('role_id',ForeignKey('roles.id'), primary_key = True))#attach role
user_assessment = Table('student_assessment',
                           Base.metadata,
                           Column('user_id',ForeignKey('users.id'),primary_key=True),
                           Column('assessment_id',ForeignKey('assessments.id'),primary_key = True))
user_grade = Table('user_grade',
                   Base.metadata,
                   Column('user_id',ForeignKey('users.id'),primary_key=True),
                   Column('grade_id',ForeignKey('grades.id'), primary_key=True))
"""
Classes
"""
#user class
class User(Base):
    __tablename__ = "users" #set tablename
    ph = argon2.PasswordHasher() #password hash method for later use
    #attributes
    id: Mapped[int] = mapped_column(Integer, primary_key=True) #set the id column as an integer row, uniquely identified
    name: Mapped[str] = mapped_column(String(50),unique=True, nullable=False)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False) #set as a string row, every entry unique and not Null
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False) #set as a string row, ever entry unique and not NULL
    password: Mapped[str] = mapped_column(String(100), nullable=False) #set as a string row, not null
    creation: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow)#datetime log for user creation
    last_login: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow,onupdate=datetime.utcnow)#tracks last login for a user
    colourblind_mode: Mapped[str] = mapped_column(SqlEnum(Colourblind),default=Colourblind.none, nullable=False)
    failed_logins: Mapped[int] = mapped_column(Integer, default=0)
    #relationships
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"))#links each user to a role
    role: Mapped[str] = relationship('Role',back_populates='users')
    lessons_created: Mapped[list["Lesson"]] = relationship('Lesson',back_populates='creator',foreign_keys='Lesson.creator_id') #list of lessons the user has created 
    lessons_enrolled: Mapped[list['Lesson']] = relationship('Lesson',secondary=user_lesson,back_populates="students") #list of lessons the user is enrolled in
    courses_created: Mapped[list['Course']] = relationship('Course',back_populates='creator',foreign_keys='Course.creator_id') # list of courses the user has created
    courses_enrolled: Mapped[list['Course']] = relationship('Course', secondary=user_course,back_populates='students') #list of courses enrolled in 
    classrooms_created: Mapped[list['Classroom']] = relationship('Classroom', back_populates='creator',foreign_keys='Classroom.creator_id') #list of classrooms created by user
    classrooms_enrolled: Mapped[list['Classroom']] = relationship('Classroom',secondary=user_classroom,back_populates='students' ) #list of classrooms the user is enrolled in
    course_directing: Mapped[list['Course']] = relationship('Course', back_populates='director',foreign_keys='Course.director_id')#list of courses the user is directing
    classroom_directing: Mapped[list['Course']] = relationship('Classroom', back_populates='director',foreign_keys='Classroom.director_id')#list of classrooms the user is directing
    progress: Mapped[list['Progress']] = relationship('Progress', back_populates='user',)
    assessments: Mapped[list['Assessment']] = relationship('Assessment',secondary=user_assessment,back_populates='students')
    grades: Mapped[list['Grade']] = relationship('Grade', secondary=user_grade, back_populates='students')
    enrollments: Mapped[list['Enrollment']] = relationship('Enrollment', back_populates='user')
    """
    password encryption methods
    """
    password: Mapped[str] = mapped_column(String(255), nullable=False)


    def set_password(self, plaintext: str) -> None:
        self.password = self.ph.hash(plaintext)

    def verify_password(self, plaintext: str) -> bool:
        try:
            ok = self.ph.verify(self.password, plaintext)
            if ok and self.ph.check_needs_rehash(self.password):
                self.password = self.ph.hash(plaintext)
            return True
        except VerifyMismatchError:
            return False


    def password_hash(self, password:str):#method of hashing the password
        self.password = self.ph.hash(password)
    def password_check(self, password:str):
        try:
            self.passwordph.verify(self.password,password)
        except VerificationError or VerifyMismatchError:
            return False
    def password_rehash(self, password:str):
        if self.ph.check_needs_rehash(self.password):
            self.password = self.ph.hash(password)
class Token(Base):
    __tablename__ = 'tokens'
    id: Mapped[int] = mapped_column(Integer, primary_key=True) #set the id column as an integer row, uniquely identified
    user_id:  Mapped[int] = mapped_column(ForeignKey('users.id'))
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow)#datetime log for user creation
    expires: Mapped[datetime] = mapped_column(DateTime(timezone=True))
#role class
class Role(Base):
    __tablename__ = 'roles' #tablename is roles
    #attributes
    id: Mapped[int] = mapped_column(Integer, primary_key=True) #id column part of the unique identifier row for this table
    title: Mapped[str] = mapped_column(String(50), unique=True, nullable=False) #name of role
    #relationship
    users: Mapped[list['User']] = relationship(back_populates='role') #define two way relationship, many users to 1 role
    permissions: Mapped[list['Permission']] = relationship('Permission',secondary=permission_role,back_populates='roles')
    #can tell this is many to  one due to list[] =, thus role.user would return a list output for all the users with that role
#permission table
class Permission(Base):
    __tablename__ = 'permissions'
    #attributes
    id: Mapped[int] = mapped_column(Integer, primary_key=True) #set the id column as an integer row, uniquely identified
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)#name of permission
    description: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)#description of the permission
    #relationships
    roles: Mapped[list['Role']] = relationship('Role',secondary=permission_role,back_populates="permissions")
# lesson entity
class Lesson(Base):
    __tablename__ = 'lessons'#name of table
    #attributes
    id: Mapped[int] = mapped_column(Integer, primary_key=True) #set the id column as an integer row, uniquely identified
    title: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)#title of lesson
    description: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)#description of lesson
    last_update: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow,onupdate=datetime.utcnow)#tracks last update of lesson
    creation: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow)#datetime log for user creation
    status: Mapped[str] = mapped_column(SqlEnum(StatusLesson),default=StatusLesson.draft, nullable = False)
    #relationships
    course_id: Mapped[int] = mapped_column(ForeignKey('courses.id'))
    course: Mapped['Course'] = relationship('Course',back_populates='lessons',foreign_keys=[course_id]) #parent course of lesson
    creator_id: Mapped[int] = mapped_column(ForeignKey('users.id'))#id of creator
    creator: Mapped['User'] = relationship('User',back_populates='lessons_created',foreign_keys=[creator_id])#creator of the lesson
    students: Mapped[list['User']] = relationship('User',secondary=user_lesson,back_populates="lessons_enrolled")#lit of students enrolled in the lesson
#course entity 
class Course(Base):
    __tablename__ = 'courses'
    #attributes
    id: Mapped[int] = mapped_column(Integer, primary_key=True) #set the id column as an integer row, uniquely identified
    title: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)#title of course
    description: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)#description of course
    last_update: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow,onupdate=datetime.utcnow)#tracks last update of course
    creation: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow)#datetime log for user creation
    status: Mapped[str] = mapped_column(SqlEnum(StatusCourse),default=StatusCourse.inactive, nullable = False)
    #relationships
    students: Mapped[list['User']] = relationship('User',secondary=user_course,back_populates="courses_enrolled")#lit of students enrolled in the lesson
    lessons: Mapped[list['Lesson']] = relationship('Lesson',back_populates='course') #many lessons to 1 course
    director_id: Mapped[int] = mapped_column(ForeignKey('users.id')) # director id of course director
    director: Mapped['User'] = relationship('User',back_populates='course_directing',foreign_keys=[director_id]) #director of course
    creator_id: Mapped[int] = mapped_column(ForeignKey('users.id')) #creator id of course creator
    creator: Mapped['User'] = relationship('User',back_populates='courses_created',foreign_keys=[creator_id]) #creator of course
    assessments: Mapped[list['Assessment']] = relationship('Assessment',back_populates='course')
    progress: Mapped[list['Progress']] = relationship('Progress',back_populates='course')
    enrollments: Mapped[list['Enrollment']] = relationship('Enrollment', back_populates='course')
# classroom entity
class Classroom(Base):
    __tablename__ = 'classrooms' #name of table for classroom 
    #attributes 
    id: Mapped[int] = mapped_column(Integer, primary_key=True) #set the id column as an integer row, uniquely identified
    title: Mapped[str] = mapped_column(String(50), unique=True, nullable=False) #title of classroom
    description: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)#description of classroom
    last_update: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow,onupdate=datetime.utcnow)#tracks last update of classroom
    creation: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow)#datetime log for user creation
    #relationships
    students: Mapped[list['User']] = relationship('User',secondary=user_classroom,back_populates="classrooms_enrolled")#lit of students enrolled in the lesson
    creator_id: Mapped[int] = mapped_column(ForeignKey('users.id'))#id of the classroom creator 
    creator: Mapped['User'] = relationship('User',back_populates='classrooms_created',foreign_keys=[creator_id])#creator of the classroom
    director_id: Mapped[int] = mapped_column(ForeignKey('users.id'))#id of the director of the classroom
    director: Mapped['User'] = relationship('User',back_populates='classroom_directing',foreign_keys=[director_id])#director of the classroom
class Assessment(Base):
    __tablename__ = 'assessments'# table name 
    #attributes
    id: Mapped[int] = mapped_column(Integer, primary_key=True) #set the id column as an integer row, uniquely identified
    creation: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow)#datetime log for assessment creation
    last_update: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow,onupdate=datetime.utcnow)#tracks last update of assesment 
    title: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    #relationships
    students: Mapped[list['User']] = relationship('User',secondary=user_assessment,back_populates="assessments")
    course_id: Mapped[int] = mapped_column(ForeignKey('courses.id'))
    course: Mapped['Course'] = relationship('Course',back_populates='assessments',foreign_keys=[course_id]) #parent course of lesson
    grade: Mapped[list['Grade']] = relationship('Grade',back_populates='assessments')
class Enrollment(Base):
    __tablename__ = 'enrollments'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow)
    #relationships
    course_id: Mapped[int] = mapped_column(ForeignKey('courses.id'))
    course: Mapped['Course'] = relationship('Course',back_populates='enrollments',foreign_keys=[course_id])
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    user: Mapped['User'] = relationship('User',back_populates='enrollments',foreign_keys=[user_id])
class Grade(Base):
    __tablename__ = 'grades'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    creation: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow)#datetime log for assessment creation
    letter: Mapped[str] = mapped_column(String(2),unique=False)
    value: Mapped[float] = mapped_column(Float, default=0.0,nullable=False)
    #relationship
    students: Mapped[list['User']] = relationship('User',secondary=user_grade,back_populates="grades")
    assessment_id: Mapped[int] = mapped_column(ForeignKey('assessments.id'))
    assessments: Mapped['Assessment'] = relationship('Assessment',back_populates='grade')
class Progress(Base):
    __tablename__ = 'progress'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    completion: Mapped[float] = mapped_column(Float, default=0.0)
    finished: Mapped[bool] = mapped_column(default=False)
    last_update: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=datetime.utcnow,onupdate=datetime.utcnow)
    #relationships
    course_id: Mapped[int] = mapped_column(ForeignKey('courses.id'))
    course: Mapped['Course'] = relationship('Course',back_populates='progress',foreign_keys=[course_id])
    user_id:  Mapped[int] = mapped_column(ForeignKey('users.id'))
    user: Mapped['User'] = relationship('User',back_populates='progress',foreign_keys=[user_id])

