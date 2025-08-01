from sqlalchemy import Column, Integer, String
from database import Base

class Employee(Base):
    __tablename__ = "employee"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(1), nullable=False)
    mobile = Column(String(10), nullable=False, unique=True)
    available_leave = Column(Integer, default=15)
