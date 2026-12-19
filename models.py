from sqlalchemy import Column, Boolean, Integer, String, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.ext.associationproxy import association_proxy
from datetime import timezone

from database import Base
from clock import get_now

# should link to posts, comments authored by user, and posts liked by user
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

class PostTopic(Base):
    __tablename__ = "post_topics"
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True)

class PostReaction(Base):
    __tablename__ = "post_reactions"
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    liked = Column(Boolean, nullable=False)

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    body = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)

    # passive_deletes: delete reaction objects without having to load them in memory
    reactions = relationship("PostReaction", cascade="all, delete-orphan", passive_deletes=True)

    # relationship is a Python-side convenience - returns a list of topic objects when you query posts.topics
    # back_populates: auto-updates the posts attribute of Topic table
    topics = relationship("Topic", secondary="post_topics", back_populates="posts")
    topic_names = association_proxy("topics", "topic")

    # all, delete-orphan: deletes all of post's comments when the post is deleted
    # and deletes comments that have been removed from comments (ie orphaned)
    comments = relationship("Comment", cascade="all, delete-orphan")

    @property
    def likes(self) -> int:
        return sum(1 for r in self.reactions if r.liked)

    @property
    def dislikes(self) -> int:
        return sum(1 for r in self.reactions if not r.liked)

class Topic(Base):
    __tablename__ = "topics"
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String, unique=True, nullable=False)
    posts = relationship("Post", secondary="post_topics", back_populates="topics")

class Comment(Base):
    __tablename__ = "comments"
    id = Column(Integer, primary_key=True, index=True)
    body = Column(String, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, nullable=False)

    # CASCADE: if the ForeignKey post id is deleted, delete this comment
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)