from fastapi import FastAPI, Depends

# Python imports and executes classes in models like User(Base)
# this registers an SQLAlchemy Table blueprint inside Base.metadata 
import models
from database import engine
from seed import seed_topics
from routers import auth, posts, profile, topics

def create_app(db_engine=engine):

    # connects to the database using db_engine
    # runs SQL CREATE TABLE statements for any registered tables that don't exist    
    models.Base.metadata.create_all(bind=db_engine)

    seed_topics(db_engine)

    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")
    app.include_router(profile.router, prefix="/profile")
    app.include_router(posts.router, prefix="/posts")
    app.include_router(topics.router, prefix="/topics")

    @app.get("/")
    def home():
        return {"message":"Welcome to Piazza!"}

    @app.get("/health", status_code=200)
    def health():
        return {"status": "ok"}

    return app