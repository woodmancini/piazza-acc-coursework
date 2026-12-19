from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

import schemas
from models import *
from security import get_current_user
from database import get_db
from clock import get_now, restore_utc

DEFAULT_POST_LIFESPAN = timedelta(days=30)

router = APIRouter()

@router.post("/", status_code=201, response_model=schemas.PostResponse)
def create_post(
    post_data: schemas.PostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    now: datetime = Depends(get_now)
):
    topic_names = [t.value for t in post_data.topics]
    topic_objects = (
        db.query(Topic)
        .filter(Topic.topic.in_(topic_names))
        .all()
    )

    expires_at = post_data.expires_at
    if expires_at is not None:
        if expires_at.tzinfo is None:
            raise HTTPException(status_code=422, detail="Expiry timestamp must be timezone-aware")
        else:
            expires_at = expires_at.astimezone(timezone.utc)
        if expires_at <= now:
            raise HTTPException(status_code=422, detail="Expiry time has already passed")
    else:
        expires_at = now + DEFAULT_POST_LIFESPAN

    new_post = Post(
        author_id=current_user.id,

        # we pass in Topic objects because that's what relationship() expects
        topics=topic_objects,

        title=post_data.title,
        body=post_data.body,
        created_at=now,
        expires_at=expires_at
    )

    db.add(new_post)
    db.commit()

    # fetches the newly committed post from the db; includes generated id, etc
    db.refresh(new_post)
    return new_post

@router.get("/", status_code=200, response_model=list[schemas.PostResponse])
def get_posts(
    is_live: bool | None = None,
    topic: schemas.TopicName | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    now: datetime = Depends(get_now)
):

    # lightweight query object, hasn't executed anything yet
    query = db.query(Post) 

    # we don't have to worry about utc because this just compares naive iso strings
    if is_live is not None:
        if is_live:
            query = query.filter(Post.expires_at > now)
        else:
            query = query.filter(Post.expires_at <= now)

    if topic is not None:
        query = (
            query.join(PostTopic, Post.id == PostTopic.post_id)
            .join(Topic, Topic.id == PostTopic.topic_id)
            .filter(Topic.topic == topic.value)
        )

    return query.all()

@router.get("/{post_id}", status_code=200, response_model=schemas.PostResponse)
def get_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    requested_post = db.query(Post).filter(Post.id == post_id).first()
    if requested_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return requested_post

# should this return 201 when creating a new reaction? and 200 when updating/doing nothing?
@router.put("/{post_id}/reaction", status_code=200, response_model=schemas.ReactionCountResponse)
def leave_reaction(
    post_id: int,
    reaction_data: schemas.ReactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    now: datetime = Depends(get_now)
):
    
    existing_post = db.query(Post).filter(Post.id == post_id).first()
    if existing_post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    if existing_post.author_id == current_user.id:
        raise HTTPException(status_code=403, detail="You cannot react to your own post")

    expires_at_naive = existing_post.expires_at
    expires_at_utc = restore_utc(expires_at_naive)
    if expires_at_utc <= now:
        raise HTTPException(status_code=409, detail="This post has expired")

    existing_reaction = db.query(PostReaction).filter_by(post_id=post_id, user_id=current_user.id).first()

    if existing_reaction is None:
        db.add(PostReaction(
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
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    now: datetime = Depends(get_now)
):

    existing_post = db.query(Post).filter(Post.id == post_id).first()
    if existing_post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    expires_at_naive = existing_post.expires_at
    expires_at_utc = restore_utc(expires_at_naive)
    if expires_at_utc <= now:
        raise HTTPException(status_code=409, detail="This post has expired")
        
    new_comment = Comment(
        body=comment_data.body,
        author_id=current_user.id,
        created_at=now,
        post_id=post_id
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    return new_comment