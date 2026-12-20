from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from datetime import datetime
from enum import Enum

class TopicName(str, Enum):
    TECH = "tech"
    HEALTH = "health"
    SPORT = "sport"
    POLITICS = "politics"

class CommentCreate(BaseModel):
    body: str = Field(pattern=r"\S")

class CommentResponse(BaseModel):
    id: int
    body: str
    author_id: int
    created_at: datetime
    post_id: int

    model_config = ConfigDict(from_attributes=True)

class ReactionCreate(BaseModel):
    liked: bool

class ReactionCountResponse(BaseModel):
    post_id: int
    likes: int
    dislikes: int

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(min_length=6)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class PostCreate(BaseModel):

    # at least one topic, no duplicates
    topics: set[TopicName] = Field(min_length=1)
    expires_at: datetime | None = None

    # /S matches at least one non-whitespace character
    body: str = Field(pattern=r"\S")
    title: str = Field(pattern=r"\S")

    # runs lower() on topics so that Tech, Health etc are accepted as valid
    @field_validator("topics", mode="before")
    @classmethod
    # value is the raw JSON value for topics
    def lowercase_topics(cls, value):
        if isinstance(value, (list, set)):
            return [v.strip().lower() if isinstance(v, str) else v for v in value]
        return value

class PostResponse(BaseModel):
    id: int
    title: str
    author_id: int
    body: str
    created_at: datetime
    expires_at: datetime
    likes: int
    dislikes: int
    topic_names: list[str]
    comments: list[CommentResponse] = []

    model_config = ConfigDict(from_attributes=True)

