Include a 400–500-word Architecture and critical reflection section, supported by an architecture diagram. Discuss:

How FastAPI, authentication, SQLAlchemy/SQLite, Docker and Kubernetes fit together in your application, including the request path and persistent storage.
Why these technologies suit the application and the trade-offs of SQLite, one replica, persistence and availability.
What you learned from implementation and testing, and which improvements you would prioritise and why.
Discuss your own design choices and what you learned from building and testing the app.

### Architecture and critical reflection

This project was super challenging!

I tried to get the most out of each tool in the system:
- I used Pydantic to check incoming "topic" tags against an enum, and a validator to convert them to lowercase (so the check was not case-sensitive)
- I investigated Python-side sqlalchemy features in models.py such as:
    - relationship() to automatically relate Post to Topic via PostTopic, and association_proxy to cleanly return a list of topics as strings (not objects)
    - Use @property to dynamically compute counts for post reactions

Little implementation details:
- SQLite strips timezone info from Python datetime objects, which broke my code when trying to compare naive to timezone-aware timestamps

The testing requirements really tested my understanding of the system. For example, I struggled to identify a bug where the database was being seeded in seed.py:
```l
from database import SessionLocal
def seed_topics():
    SessionLocal = sessionmaker(bind=db_engine)
    db = SessionLocal()
```
This only ever seeded the local database and not the test one, because seed_topics was linked to the global SessionLocal factory object. I thought this would be taken care of by the dependency override for get_db, but that only happens later in the app start-up timeline. So when I queried the test database for posts filtered by topic, it only ever returned an empty list because there were no topics in the database at all.
The fix: pass in the engine used in create_app, which does get overridden, and create fresh Session just for seed_topics:
```
def seed_topics(db_engine):
    Session = sessionmaker(bind=db_engine)
    db = Session()
```

