from fastapi import FastAPI, Depends

# Python imports and executes classes in models like User(Base)
# this registers an SQLAlchemy Table blueprint inside Base.metadata 
import models
from database import engine, get_db
from seed import seed_topics
from routers import auth, profile

def create_app(db_engine=engine):

    # connects to the database using db_engine
    # runs SQL CREATE TABLE statements for any registered tables that don't exist    
    models.Base.metadata.create_all(bind=db_engine)
    seed_topics()

    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")
    app.include_router(profile.router, prefix="/profile")

    # TO DO: include profile router

    @app.get("/")
    def home():
        return {"message":"Welcome to Piazza!"}

    @app.get("/topics")
    def topics(db : Session = Depends(get_db)):
        topics = [
            row.topic for row in db.query(models.Topic).all()
        ]
        return {"topics":topics}

    return app