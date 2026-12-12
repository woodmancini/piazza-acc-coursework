from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

import schemas
import models
from security import get_current_user
from database import get_db

router = APIRouter()

@router.post("/", status_code=201, response_model=schemas.PostResponse)
def create_post(
    post_data: schemas.PostCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    matched_topics = []
    #{existing_topic for existing_topic in db.query(models.Topic).all()}
    for topic in post_data.topics:
        matched_topic = db.query(models.Topic).filter(models.Topic.topic == topic.lower()).first()
        if matched_topic is None:
            raise HTTPException(status_code=422, detail=f"Topic not allowed")
        matched_topics.append(matched_topic)

    now = datetime.now(timezone.utc)

    new_post = models.Post(
        author=current_user.username,

        # contained in Pydantic schema:
        topics=matched_topics,
        title=post_data.title,
        body=post_data.body,

        # metadata:
        created_at=now,
        expires_at=now + timedelta(days=30),
        likes=0,
        dislikes=0
    )

    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

@router.get("/", status_code=200, response_model=list[schemas.PostResponse])
def get_posts(
    live: bool | None = None,
    topic: str | None = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    if live is not None:
        if topic is not None:
            if live:
                live_posts_by_topic = (
                    db.query(models.Post)
                    .filter(models.Post.expires_at > now)
                    .filter(models.Post.topic_names.contains(topic.lower()))
                    .all()
                )
                return live_posts_by_topic
        else:
            expired_posts = db.query(models.Post).filter(models.Post.expires_at < now).all()
            return expired_posts
        
        # if there are no live posts?
        # how to combine 


@router.get("/{post_id}", status_code=200) # should return a list of posts
def get_post():
    ...

@router.get("/{post_id}/reaction", status_code=200) # should updated reaction counts
def react():
    ...

@router.get("/{post_id}/comments", status_code=200) # return created comment
def create_comment():
    ...