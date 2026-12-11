from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta

import models
from security import get_current_user

router = APIRouter()

@router.post("/post", status_code=201) # do I need a PostResponse schema?
def create_post(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
    post_data = schemas.PostCreate
):

    topics = {row.topic for row in db.query(models.Topic).all()}
    topic_lower = post_data.topic.strip().lower()
    if topic_lower not in topics:
        raise HTTPException(status_code=422, detail=f"Topic must be one of the following: {topics}")
    
    new_post = models.Post(
        author=current_user,

        # contained in Pydantic schema:
        topic=post_data.topic,
        title=post_data.title,
        body=post_data.body,

        # metadata:
        created_at=datetime.now(timezone.utc).timestamp()
        expires_at=created_at + timedelta(days=30)
        is_live=True,
        likes=0,
        dislikes=0
        #comments=
    )



