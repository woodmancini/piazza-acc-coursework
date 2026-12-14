from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timezone

import models, schemas
from security import get_current_user
from database import get_db

#TO DO 
router = APIRouter()

# does this need to return a schema?
@router.get("/")
def topics(db : Session = Depends(get_db)):
    topics = [
        row.topic for row in db.query(models.Topic).all()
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
        db.query(models.Post)
        .join(models.PostTopics, models.Post.id == models.PostTopics.post_id)
        .outerjoin(models.PostReaction, models.Post.id == models.PostReaction.post_id)      
        .filter(models.Post.expires_at > now)
        .filter(models.PostTopics.topics == topic.lower())
        .group_by(models.Post.id)
        .order_by(func.count(models.PostReaction.liked).desc(), 
            models.Post.created_at.desc(), 
            models.Post.id.asc())
        .first()
    )

    if most_active is None:
        return []

    return [most_active]
