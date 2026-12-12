from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

import schemas
import models
from security import get_current_user
from database import get_db

router = APIRouter()

@router.post("/", status_code=201, response_model=schemas.PostResponse) # do I need a PostResponse schema?
def create_post(
    post_data: schemas.PostCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    existing_topics = {row.topic for row in db.query(models.Topic).all()}
    for topic in post_data.topics:
        if topic.lower() not in existing_topics:
            raise HTTPException(status_code=422, detail=f"Topic must be one of the following: {existing_topics}")

    now = datetime.now(timezone.utc)

    new_post = models.Post(
        author=current_user.username,

        # contained in Pydantic schema:
        topic=post_data.topics,
        title=post_data.title,
        body=post_data.body,

        # metadata:
        created_at=now,
        expires_at=now + timedelta(days=30),
        is_live=True,
        likes=0,
        dislikes=0
    )

    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

@router.get("/", status_code=200, response_model=list[schemas.PostResponse]) # should return a list of posts
def get_posts(
    status: bool | None = None,
    topic: str | None = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ...

@router.get("/{post_id}", status_code=200) # should return a list of posts
def get_post():
    ...

@router.get("/{post_id}/reaction", status_code=200) # should updated reaction counts
def react():
    ...

@router.get("/{post_id}/comments", status_code=200) # return created comment
def create_comment():
    ...