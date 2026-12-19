from sqlalchemy.orm import sessionmaker
from models import Topic
from schemas import TopicName

TOPICS = [topic.value for topic in TopicName]

# seed using the engine that's passed in, so that it works for test database as well
def seed_topics(db_engine):
    Session = sessionmaker(bind=db_engine)
    db = Session()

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