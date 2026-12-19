Include a 400–500-word Architecture and critical reflection section, supported by an architecture diagram. Discuss:

How FastAPI, authentication, SQLAlchemy/SQLite, Docker and Kubernetes fit together in your application, including the request path and persistent storage.
Why these technologies suit the application and the trade-offs of SQLite, one replica, persistence and availability.
What you learned from implementation and testing, and which improvements you would prioritise and why.
Discuss your own design choices and what you learned from building and testing the app.

### Architecture and critical reflection

I tried to get the most out of each tool in the system:
- I used Pydantic to check 
This project was super challenging!

The testing requirements really tested my understanding of the system. For example, I struggled to identify a bug where the database was being seeded in seed.py:
```
from database import SessionLocal
def seed_topics():
    SessionLocal = sessionmaker(bind=db_engine)
    db = SessionLocal()
```
This only ever seeded the local database and not the test one, because seed_topics was linked to the global SessionLocal factory object. I thought this would be taken care of by the dependency override for get_db, but that only happens later in the app start-up timeline.
So when I queried the test database for posts fildered by topic, it only ever returned an empty list because there were no topics in the database at all.
The fix: pass in the engine used in create_app, which does get overridden, and create fresh Session just for seed_topics:
```
def seed_topics(db_engine):
    Session = sessionmaker(bind=db_engine)
    db = Session()
```

