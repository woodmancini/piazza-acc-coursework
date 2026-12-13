from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Table
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError 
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
    for topic in post_data.topics:
        matched_topic = db.query(models.Topic).filter(models.Topic.topic == topic.lower()).first()
        if matched_topic is None:
            # should probably list all valid topics
            raise HTTPException(status_code=422, detail=f"Topic not allowed")
        matched_topics.append(matched_topic)

    now = datetime.now(timezone.utc)

    if post_data.expires_at is None:
        post_data.expires_at = now + timedelta(days=30)

    new_post = models.Post(
        author_id=current_user.id,
        topics=matched_topics,
        title=post_data.title,
        body=post_data.body,
        created_at=now,
        expires_at=post_data.expires_at,
    )

    db.add(new_post)
    db.commit()

    # fetches the newly committed post from the db; includes generated id, etc
    db.refresh(new_post)
    return new_post

@router.get("/", status_code=200, response_model=list[schemas.PostResponse])
def get_posts(
    is_live: bool | None = None,
    topic: str | None = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # lightweight query object, hasn't executed anything yet
    query = db.query(models.Post) 

    if is_live is not None:
        now = datetime.now(timezone.utc)
        if is_live:
            query = query.filter(models.Post.expires_at > now)
        else:
            query = query.filter(models.Post.expires_at <= now)

    if topic is not None:
        query = query.filter(models.Post.topic_names.contains(topic.lower()))

    return query.all()

@router.get("/{post_id}", status_code=200, response_model=schemas.PostResponse)
def get_post(
    post_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    requested_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if requested_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return requested_post

@router.put("/{post_id}/reaction", status_code=200, response_model=schemas.ReactionCountResponse)
def leave_reaction(
    post_id: int,
    reaction_data: schemas.ReactionCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    
    existing_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if existing_post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    if existing_post.author_id == current_user.id:
        raise HTTPException(status_code=403, detail="You cannot react to your own post")

    if not existing_post.is_live:
        raise HTTPException(status_code=409, detail="This post has expired")

    existing_reaction = db.query(models.PostReaction).filter_by(post_id=post_id, user_id=current_user.id).first()

    if existing_reaction is None:
        db.add(models.PostReaction(
            post_id=post_id,
            user_id=current_user.id,
            liked=reaction_data.liked
        ))
        db.commit()
        
    # change the reaction if necessary, but if it's the same do nothing (idempotent)
    elif existing_reaction.liked != reaction_data.liked:
        existing_reaction.liked = reaction_data.liked
        db.commit()

    return schemas.ReactionCountResponse(
        post_id=post_id,
        likes=existing_post.likes,
        dislikes=existing_post.dislikes
    )

@router.post("/{post_id}/comments", status_code=201, response_model=schemas.CommentResponse)
def create_comment(
    post_id: int,
    comment_data: schemas.CommentCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    new_comment = models.Comment(
        body=comment_data.body,
        author_id=current_user.id,
        created_at=now,
        post_id=post_id
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    return new_comment