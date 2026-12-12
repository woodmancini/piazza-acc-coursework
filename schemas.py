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

# can i make expires_at optional? and have a default lifespan for posts
class PostCreate(BaseModel):
    topics: list[str]
    expires_at: datetime

    # /S matches at least one non-whitespace character
    body: str = Field(pattern=r"\S")
    title: str = Field(pattern=r"\S")

class CommentResponse(BaseModel):
    id: int
    body: str
    author: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
    
class PostResponse(BaseModel):
    id: int
    title: str
    author: str
    body: str
    created_at: datetime
    expires_at: datetime
    is_live: bool
    likes: int
    dislikes: int
    comments: list[CommentResponse] = []

    model_config = ConfigDict(from_attributes=True)