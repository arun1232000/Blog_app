from .database import Base
from sqlalchemy import Column, Integer, String, Boolean,ForeignKey

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, nullable=False)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    published = Column(Boolean, default=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer,primary_key=True, nullable=False)
    full_name = Column(String, nullable=False)
    user_name = Column(String, nullable=False)
    password = Column(String,nullable=False)
    
