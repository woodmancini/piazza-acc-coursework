from pydantic import BaseModel, ConfigDict, EmailStr, Field
from datetime import datetime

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
    topics: list[str]
    expires_at: datetime | None = None

    # /S matches at least one non-whitespace character
    body: str = Field(pattern=r"\S")
    title: str = Field(pattern=r"\S")

class PostResponse(BaseModel):
    id: int
    title: str
    author_id: int
    body: str
    created_at: datetime
    expires_at: datetime
    is_live: bool
    likes: int
    dislikes: int
    comments: list[CommentResponse] = []

    model_config = ConfigDict(from_attributes=True)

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