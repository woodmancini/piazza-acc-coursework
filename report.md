## Report

My name:
Edward Emmett

Commit SHA:


Github URL:
https://github.com/woodmancini/piazza-acc-coursework.git

Docker hub:
https://hub.docker.com/repository/docker/woodmancini/piazza/general

### Architecture and critical reflection

Tracing the request path:
- Request hits the VM port, and is forwarded to the container port where Uvicorn is listening.
- FastAPI matches the request type (GET, POST) and endpoint to the corresponding function in my Python code.
- Pydantic checks that incoming data fits the required shape.
- Database connections are passed in as FastAPI dependencies; queries return Python objects thanks to SQLAlchemy object-relational mapping.
- Posts/reactions/comments are created as Python objects inheriting from Base, which SQLAlchemy then passes seamlessly to the database.
- Pydantic checks outgoing data (ie HTTP request responses) adhere to predefined data types.

Tradeoffs: SQLite is a good choice as it's lightweight, easy to spin up, portable (it's just one .db file) and can live alongside the application in a volume. However it is missing granular control over user permissions (it's limited to Linux user file permissions on the server), and it does not allow concurrent writes (which limits performance).

Pydantic provides much needed type safety but I do wonder if strongly-typed languages like Java would work better for this kind of backend application.

This project was quite challenging to implement!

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

### Automated testing
test_auth covers basics like registering a user, logging in, hashing passwords correctly, preventing duplicate registrations by the same user, etc.
test_case covers the whole TC1-20 suite. I used a @fixture to register and log in the four test users, but otherwise the test cases all take place sequentially in one long test. I didn't know how to replicate the state of the database between tests without just copy-pasting requests so I decided not to.
test_create covers rules for creating posts/reactions/comments, such as empty comments and posts being rejected, reactions/comments on expired posts, data persisting in the database between sessions, tiebreak logic for ranked posts, etc.
In future I think I would try to integrate writing tests with the app development - ie create an endpoint and then write tests for that endpoint straight away, rather than writing them all in one go at the end. I only realised that certain features weren't working (like filtering by topic) during the testing phase.

All tests are currently passing. The database is isolated via dependency overrides and a TestClient fixture, a similar approach is used to inject a FakeClock dependency that is used to control time.

### Deployment
I found this phase challenging too. I'm still not very clear on the advantages of Kubernetes over Docker for an application of this size. I opted to pull the container image from Docker Hub in GKE, rather than using the Artifact Registry, for simplicity. I installed Docker for desktop locally to make testing deployment easier before I actually ran it on the Google Cloud VM - I'm glad I did, as running Python 3.12 over 3.14 did cause some issues (specifically with Pydantic schemas referencing other schemas that are created further down in the script).
I did my best to capture screenshots of the deployed app in action on the VM and GKE, but probably fell short of the requirements. I definitely need to do development my understanding of the deployment phase, and familiarity with the tools (Linux shell, Google Cloud, Kubernetes Engine, Docker Hub vs Artifact Registry etc).

### AI Declaration
I used Google Gemini to assist with debugging, especially when testing. I also used it to troubleshoot connection errors (like forwarding from the wrong VM port to the container), generate shell commands (especially the more complicated Docker and GKE ones) and to explain technical concepts, and to format the ReadME .md file.