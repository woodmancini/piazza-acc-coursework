from sqlalchemy import Column, Integer, String

from database import Base

# TO DO: create models (tables) needed for the database
# User
# Post
# Topics? etc

# no username?
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)