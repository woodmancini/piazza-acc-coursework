## Development log for Piazza messageboard - Edward Emmett

### 27/11/2026
- Mostly adapting set-up from the labs to put basic framework in place

### 29/11/2026
- Finish auth.py, still needs testing

### 11/12/2026
- Set-up from BBK computer labs: use conda to update Python installation and create virtual environment
- Added /profile/me and tested login and authentication (using JWT bearer token) at localhost address http://127.0.0.1:8000/docs
- Started to add tests in auth_test

### 12/12/2026
- SQLAlchemy deep-dive: new data types ie DateTime, foreign keys, relationship() tables vs just using joins in the actual query, best way to seed the database with Topics, dealing with UTC timestamps when sqlite strips tzinfo. 
- How to store the is_live status and return it with Pydantic: a python @property in the sqlalchemy model means that the model still maps cleanly to the PostResponse schema and I can easily return new_post
- Pydantic schemas: how to guarantee non-empty strings? Field(pattern=r"\S") matches at least one non-whitespace character

### 13/12/2026
- Creating a default option for expiry: if the user doesn't specify, post lifespan defaults to 30 days
- get_post endpoint working, making sure user is validated
- get_posts endpoint working, with filters (is_live and topic). I learned that query objects can be built sequentially (to implement the filters) before hitting the database
- create_comment now working, checks for empty string
- reaction now working, including all checks: idempotence, one reaction per user per post, live posts only, ability to change reaction

#### Design decisions: is relationship() worth it in my sqlalchemy models?
- Pros: 
    - it allows me to return a model directly. Attributes (is_live, likes, dislikes) are computed automatically and map cleanly to the PostResponse schema
    - automatic delete behaviour (cascade, delete-orphan)
- Cons: 
    - it's annoying and doesn't always simplify queries
    - weird performance stuff?

### 14/12/2026
- Secret key needs to persist - where is it stored on the server?
- I realise that I implemented reaction request as a boolean (true for like, false for dislike) instead of {"value": "like"} or {"value": "dislike"}.
- Created an enum for topic names in schemas, which is also used to seed the database

### 18/12/2026
- Wrote lots of tests
- Design decision: how to create a controllable clock? I replaced datetime.now in production code with a dependency that can be overridden to return a fake clock
- So far, all test cases happen sequentially in one mega test. This is bad because one assert statement failing prevents all subsequent asserts from running, potentially hiding other failures

### 19/12/2026
- Bug hunt: filtering posts by topic was not working. Turns out seed.py was only ever seeding the local database because it used the global SessionLocal. Fix: pass in the db_engine used in create_app, and use a new sessionmaker and Session to seed the database.
- Trouble with utc timestamps: SQLite strips timezone info, so everything coming out of the database is naive. So I need to manually restore tzinfo using clock.restore_utc
- All test cases working, but need to be split up
- I created fixtures to register and log in users, but didn't know how to split up the test_case while recreating the state between tests

### 20/12/2026
- Used the code from Week 3 to refactor refactor client and create app_factory fixtures, much easier way to test that database persists between sessions
- I don't understand if I need to create a Linux account on the VM, like student in the tutorials
- I created a user piazza-admin
- Should tests/ be uploaded to Docker? Or does it go in .dockerignore?
- Troubleshooting Docker startup: some classes in schemas.py didn't run because they depended on classes defined later in the script. Apparently this is a Python 3.12 vs 3.14 issue.
- Not sure if I need to use Artifact Registry - I'm going to stick with Docker Hub for simplicity