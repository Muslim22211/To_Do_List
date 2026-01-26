from sqlalchemy import Column, ForeignKey, Integer, String, DateTime
from database import Base



class User(Base):
    
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(), unique=True, index=True)
    password = Column(String())
    

    
class Tasks(Base):
    __tablename__ = "Tasks"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String)
    
    # нав доб кардем
    user_id = Column(ForeignKey('users.id'))
    