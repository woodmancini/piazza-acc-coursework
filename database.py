from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_PATH = Path(__file__).resolve().parent / "piazza.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# engine manages how app talks to database
# create_engine sets up the Dialect (ie flavour of sql) and connection pool
# the engine maintains a pool of open connections, hands them out when needed, and recycles them back into the pool when a request finishes
# connect_args passes dictionary arguments directly to the underlying database driver (bypassing SQLAlchemy)
# fastapi can pass requests between multiple thread pools; whereas default sqlite3 only allows the thread that created the connection to access database
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread":False}
)

# SessionLocal is a factory that stores configuration options, and calling SessionLocal() returns a new Session object
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()