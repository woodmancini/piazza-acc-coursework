from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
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

@router.get("/{topic}/most-active", status_code=200)
def get_most_active_post(db : Session = Depends(get_db)): # return a list containing single most active post or empty list
    ...