* Create development-log.md in the root of your repository. Update, commit and push it as you work, with at least one entry for each of the five milestones.

* Each entry should briefly record the date, work completed, a key decision or problem, related commit links, and any sources or permitted assistance used. For permitted AI assistance, identify the tool and purpose; keep prompts and outputs private.

* The log supports your existing development evidence and carries no additional marks. It does not replace the report milestone table or Moodle declaration.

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
- Creating a default option for expiry: if thee user doesn't specify, post lifespan defaults to 30 days
- get_post endpoint working, making sure user is validated
- get_posts endpoint working, with filters (is_live and topic). I learned that query objects can be built sequentially (to implement the filters) before hitting the database
- create_comment now working, checks for empty string
- reaction now working, including all checks: idempotence, one reaction per user per post, live posts only, ability to change reaction
- I really need to start writing tests!