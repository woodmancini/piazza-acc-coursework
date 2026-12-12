from fastapi import APIRouter, Depends

import models
from security import get_current_user
from database import get_db

router = APIRouter()

# should return all of user's posts and comments?
@router.get("/me")
def get_profile(current_user: models.User = Depends(get_current_user)):
    # only runs if get_current_user returns a valid user
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email
    }