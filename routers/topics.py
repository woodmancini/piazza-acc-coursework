from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timezone

from models import Post, PostReaction, PostTopics, Topic
import schemas
from security import get_current_user
from database import get_db

#TO DO 
router = APIRouter()

# does this need to return a schema?
@router.get("/", status_code=200, response_model=[schemas.PostResponse])
def topics(db : Session = Depends(get_db)):
    topics = [
        row.topic for row in db.query(Topic).all()
    ]
    return {"topics":topics}

@router.get("/{topic}/most-active", status_code=200, response_model=list[schemas.PostResponse])
def get_most_active_post(
    topic: schemas.TopicName,
    db : Session = Depends(get_db)
):
    now = datetime.now(timezone.utc)

    # outerjoin: posts with zero reactions can still be the most active
    # func.count does not count NULLs
    most_active = (
        db.query(Post)
        .join(PostTopics, Post.id == PostTopics.post_id)
        .outerjoin(PostReaction, Post.id == PostReaction.post_id)      
        .filter(Post.expires_at > now)
        .filter(PostTopics.topics == topic.value)
        .group_by(Post.id)
        .order_by(func.count(PostReaction.liked).desc(), 
            Post.created_at.desc(), 
            Post.id.asc())
        .first()
    )

    return [most_active]