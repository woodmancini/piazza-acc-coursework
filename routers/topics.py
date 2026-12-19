from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timezone

from models import Post, PostReaction, PostTopic, Topic, User
from clock import get_now, restore_utc
import schemas
from security import get_current_user
from database import get_db

#TO DO 
router = APIRouter()

@router.get("/", status_code=200)
def topics(db : Session = Depends(get_db)):
    topics = [
        t.value for t in schemas.TopicName
    ]
    return {"topics":topics}

@router.get("/{topic}/most-active", status_code=200, response_model=schemas.PostResponse | list)
def get_most_active_post(
    topic: schemas.TopicName,
    current_user: User = Depends(get_current_user),
    db : Session = Depends(get_db),
    now: datetime = Depends(get_now)
):

    print(topic)
    print(topic.value)
    # outerjoin: posts with zero reactions can still be the most active
    # func.count does not count NULLs
    most_active = (
        db.query(Post)
        .join(PostTopic, Post.id == PostTopic.post_id)
        .join(Topic, PostTopic.topic_id == Topic.id)
        .outerjoin(PostReaction, Post.id == PostReaction.post_id)
        .filter(Post.expires_at > now)
        .filter(Topic.topic == topic.value)
        .group_by(Post.id)
        .order_by(func.count(PostReaction.liked).desc(), 
            Post.created_at.desc(), 
            Post.id.asc())
        .first()
    )

    if most_active is None:
        return []

    return most_active