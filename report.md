Include a 400–500-word Architecture and critical reflection section, supported by an architecture diagram. Discuss:

How FastAPI, authentication, SQLAlchemy/SQLite, Docker and Kubernetes fit together in your application, including the request path and persistent storage.
Why these technologies suit the application and the trade-offs of SQLite, one replica, persistence and availability.
What you learned from implementation and testing, and which improvements you would prioritise and why.
Discuss your own design choices and what you learned from building and testing the app.

### Architecture and critical reflection

This project was super challenging!

I tried to get the most out of each tool in the system:
- I used Pydantic to check incoming "topic" tags against an enum, and a validator to convert them to lowercase (so the check was not case-sensitive, ie users could pass in Sport or TECH)
- I investigated Python-side sqlalchemy features in models.py such as:
    - relationship() to automatically relate Post to Topic via PostTopic, and handle inserts/deletions automatically. BUT, it runs extra queries in the background (which could impact performance), doesn't actually simplify query syntax that much, and adds a layer of complexity.
    - association_proxy to cleanly return a list of topics as strings (not objects).
    - @property to dynamically compute counts for post reactions. I also used it to dynamically check for is_live status, but then had to refactor when I started using the FakeClock dependency.

There were lots of implementation details that tripped me up, such as:
- SQLite strips timezone info from Python datetime objects, which broke my code when trying to compare naive to timezone-aware timestamps.

I learned about dependency injection, using FastAPI Depends() and pytest @fixture. At first the syntax looked like a tangled mess of yields and nested functions. But gradually I learned how it worked, and was able to inject my own get_now dependency to retrieve current time, which can be overridden to create a controllable clock for testing expiries.

The testing requirements really challenged my understanding of the system. For example, I struggled to identify a bug where the database was being seeded in seed.py:
```
from database import SessionLocal
def seed_topics():
    SessionLocal = sessionmaker(bind=db_engine)
    db = SessionLocal()
```
This only ever seeded the local database and not the test one, because seed_topics was linked to the global SessionLocal factory object. I thought this would be taken care of by the dependency override for get_db, but that only happens later in the app start-up timeline. So when I queried the test database for posts filtered by topic, it only ever returned an empty list because there were no topics in the database at all.
The fix was to pass in the engine used in create_app, which does get overridden, and create a fresh Session just for seed_topics:
```
def seed_topics(db_engine):
    Session = sessionmaker(bind=db_engine)
    db = Session()
```

