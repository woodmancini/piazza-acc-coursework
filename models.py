from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.ext.associationproxy import association_proxy
from datetime import datetime, timezone

from database import Base

# should link to posts, comments authored by user, and posts liked by user
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

# association table: records which posts are associated with which topic
# doesn't need the Python Class wrapper because we never query it directly
post_topics = Table(
"post_topics",

# we explicitly pass in Base.metadata so it will store this Table in its registry
# (this happens automatically with Classes that extend Base)
Base.metadata,
Column("post_id", Integer, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
Column("topic_id", Integer, ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True)
)

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, index=True)
    author = Column(String, ForeignKey("users.username"), nullable=False)
    title = Column(String, nullable=False)
    body = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    likes = Column(Integer, nullable=False)
    dislikes = Column(Integer, nullable=False)

    # relationship is a Python-side convenience - returns a list of topics as strings when you query posts.topics
    # back_populates: auto-updates the posts attribute of Topic table
    topics = relationship("Topic", secondary=post_topics, back_populates="posts")

    # returns topics as a list of strings
    topic_names = association_proxy("topics", "topic")

    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan",)

    # purely a python property that only runs on loaded objects in memory
    # ie works with pydantic postresponse
    @property
    def is_live(self) -> bool:
        exp = self.expires_at

        # sqlite strips tzinfo on read so you have to replace it
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        return exp > datetime.now(timezone.utc)

class Topic(Base):
    __tablename__ = "topics"
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String, unique=True, nullable=False)
    posts = relationship("Post", secondary=post_topics, back_populates="topics")

# TO DO comments should delete on post deletion
class Comment(Base):
    __tablename__ = "comments"
    id = Column(Integer, primary_key=True, index=True)
    body = Column(String, nullable=False)
    author = Column(String, ForeignKey("users.username"), nullable=False)
    created_at = Column(DateTime, nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    post = relationship("Post", back_populates="comments")