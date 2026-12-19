from datetime import datetime, timezone

# getting current time is a dependency so that we can inject controllable clock for testing
def get_now():
    return datetime.now(timezone.utc)

# timestamp objects are immutable, return a new one when you modify
def restore_utc(timestamp):
    if timestamp.tzinfo is None:
        return timestamp.replace(tzinfo=timezone.utc)
    return timestamp