from sqlalchemy import Column, Integer, String, Time, Boolean, ForeignKey

from database import Base

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, index=True)
    author = Column(String, ForeignKey("users.username"), nullable=False)
    topic = Column(String, ForeignKey("topics.topic"), nullable=False)
    title = Column(String, nullable=False)
    body = Column(String, nullable=False)
    created_at = Column(Time, nullable=False)
    expires_at = Column(Time, nullable=False)
    is_live = Column(Boolean, nullable=False)
    likes = Column(Integer, nullable=False)
    dislikes = Column(Integer, nullable=False)
    # comments = Column()
    # TO DO - comments is what, a list of ids from Comment?

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

class Topic(Base):
    __tablename__ = "topics"
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String, unique=True, nullable=False)

class Comment(Base):
    __tablename__ = comments
    id = Column(Integer, primary_key=True, index=True)
    comment = Column(String, nullable=False)
    author = Column(String, ForeignKey("users.username"), nullable=False)
    created_at = Column(Time, nullable=False)