from database import SessionLocal
from models import Topic
from schemas import TopicName

TOPICS = [topic.value for topic in TopicName]

def seed_topics():

    db = SessionLocal()

    try:

        existing = {t.topic for t in db.query(Topic).all()}

        new_topics = [
            Topic(topic=name) # create a new Topic instance
            for name in TOPICS # for every topic
            if name not in existing # that was not found in the database
        ]

        if new_topics:
            db.add_all(new_topics)
            db.commit()

    finally: db.close()