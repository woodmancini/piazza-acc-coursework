from security import hash_password, verify_password
from datetime import datetime, timedelta, timezone
from security import ALGORITHM, SECRET_KEY
from routers.posts import DEFAULT_POST_LIFESPAN

import json
import jwt
import pytest
from datetime import datetime, timedelta, timezone

USER = {"username": "testuser", "email": "testuser@example.com", "password": "password123"}
USER_INCORRECT_PASSWORD = {"username": "testuser", "email": "testuser@example.com", "password": "incorrect_password"}

TECH_POST_OLGA = {
  "topics": [
    "tech"
  ],
  "body": "...and I love tech",
  "title": "I'm Olga"
}

TECH_POST_NICK = {
  "topics": [
    "tech"
  ],
  "body": "...and I love tech",
  "title": "I'm Nick"
}

TECH_POST_MARY = {
  "topics": [
    "tech"
  ],
  "body": "...and I love tech",
  "title": "I'm Mary"
}

HEALTH_POST_NESTOR = {
  "topics": [
    "health"
  ],
  "body": "...and I love health",
  "title": "I'm Nestor"
}


    # Also test duplicate registration, 
    # incorrect login, 
    # invalid and expired tokens, 
# invalid input, 
# missing resources, 
# repeated and switched reactions, 
# empty comments, 
# multiple-topic posts, 
# ranking ties and 
# empty ranking results.

# Test expiry immediately before, exactly at and after the boundary. 
# Include an automated check that stored data survives closing and reopening the application against the same temporary database file.

TEST_USERS = [
    {"username": "olga", "email": "olga@example.com", "password": "OlgaPass!2026"},
    {"username": "nick", "email": "nick@example.com", "password": "NickPass!2026"},
    {"username": "mary", "email": "mary@example.com", "password": "MaryPass!2026"},
    {"username": "nestor", "email": "nestor@example.com", "password": "NestorPass!2026"},
]

COMMENTS = [
    "Nice one!",
    "Couldn't agree more"
]

def test_invalid_input(client):
    registered = client.post("/auth/register", json=USER)

def test_cases(client, clock):
    # Olga, Nick, Mary and Nestor register successfully
    # All four users log in and receive tokens
    auth_headers = {}
    for test_user in TEST_USERS:
        registered = client.post("/auth/register", json=test_user)
        assert registered.status_code == 201
        login = client.post("/auth/login", json=test_user)
        assert login.status_code == 200
        token = login.json()["access_token"]
        auth_headers[test_user["username"]] = {"Authorization": f"Bearer {token}"}

    # Olga’s request without a token is rejected
    response = client.post("/posts", json=TECH_POST_OLGA)
    assert response.status_code == 401

    # Olga creates a Tech post with an expiry timestamp
    expiry = clock() + timedelta(minutes=30)
    TECH_POST_OLGA["expires_at"] = expiry.isoformat()
    response = client.post("/posts", headers=auth_headers["olga"], json=TECH_POST_OLGA)
    assert response.status_code == 201

    # Nick creates another Tech post
    response = client.post("/posts", headers=auth_headers["nick"], json=TECH_POST_NICK)
    assert response.status_code == 201
    nick_post_id = response.json()["id"]

    # Mary creates another Tech post
    response = client.post("/posts", headers=auth_headers["mary"], json=TECH_POST_MARY)
    assert response.status_code == 201
    mary_post_id = response.json()["id"]

    # Tech browsing returns three posts with no initial reactions or comments
    response = client.get("/posts", headers=auth_headers["olga"], params={"topic": "tech"})
    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 3
    for post in posts:
        assert post["topic_names"] == ["tech"]
        assert post["likes"] == 0 and post["dislikes"] == 0
        assert len(post["comments"]) == 0

    def react(post_id, user, liked, expected_code):
        response = client.put(f"posts/{post_id}/reaction", headers=auth_headers[user], json={"liked": liked})
        assert response.status_code == expected_code

    # Nick and Olga like Mary’s post
    # Nestor likes Nick’s post and dislikes Mary’s post
    # Mary’s attempt to like her own post is rejected
    reactions = [
        (mary_post_id, "nick", True, 200),
        (mary_post_id, "olga", True, 200),
        (nick_post_id, "nestor", True, 200),
        (mary_post_id, "nestor", False, 200),
        (mary_post_id, "mary", True, 403)
    ]

    for reaction in reactions:
        # unpack tuple into args
        react(*reaction)

    # Counts show Mary with two likes and one dislike, and Nick with one like
    response = client.get(f"posts/{mary_post_id}", headers=auth_headers["nestor"])
    assert response.status_code == 200
    post = response.json()
    assert post["likes"] == 2 and post["dislikes"] == 1
    response = client.get(f"posts/{nick_post_id}", headers=auth_headers["nestor"])
    assert response.status_code == 200
    post = response.json()
    assert post["likes"] == 1 and post["dislikes"] == 0

    # Nick and Olga each add at least two comments to Mary’s post
    for comment in COMMENTS:
        response = client.post(f"posts/{mary_post_id}/comments", headers=auth_headers["nick"], json={"body": comment})
        assert response.status_code == 201
        response = client.post(f"posts/{mary_post_id}/comments", headers=auth_headers["olga"], json={"body": comment})
        assert response.status_code == 201

    # Browsing returns the correct reaction counts and comments
    response = client.get(f"posts/{mary_post_id}", headers=auth_headers["nestor"])
    assert response.status_code == 200
    post = response.json()
    assert post["likes"] == 2 and post["dislikes"] == 1
    assert len(post["comments"]) == 4

    # Nestor creates a Health post
    response = client.post("/posts", headers=auth_headers["nestor"], json=HEALTH_POST_NESTOR)
    assert response.status_code == 201
    nestor_post_id = response.json()["id"]

    # Health browsing returns the appropriate Health post
    response = client.get("/posts", headers=auth_headers["olga"], params={"topic": "health"})
    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 1

    # Mary comments on Nestor’s live Health post
    response = client.post(f"posts/{nestor_post_id}/comments", headers=auth_headers["nick"], json={"body": "Can't put a price on health"})
    assert response.status_code == 201

    # Mary’s attempted reaction after its expiry is rejected
    clock.advance(DEFAULT_POST_LIFESPAN)
    react(nestor_post_id, "mary", True, 409)

    # The expired Health post remains readable with its existing comment
    response = client.get(f"posts/{nestor_post_id}", headers=auth_headers["nestor"])
    assert response.status_code == 200
    post = response.json()
    assert len(post["comments"]) == 1

    # Expired-post browsing for Sport returns an empty list when none exist
    response = client.get("/posts", headers=auth_headers["olga"], params={"topic": "sport", "is_live": False})
    assert response.json() == []

    # Mary’s post is the most-active Tech post while the relevant Tech posts remain live
    response = client.get(f"/topics/tech/most-active", headers=auth_headers["olga"])
    assert response.status_code == 200
    post = response.json()
    print(post)
    assert post["id"] == mary_post_id






def test_duplicate_registration(client):
    registered = client.post("/auth/register", json=USER)
    assert registered.status_code == 201
    duplicate = client.post("/auth/register", json=USER)
    assert duplicate.status_code == 409
    assert duplicate.json() == {"detail": "Email already registered"}

def test_incorrect_login(client):
    registered = client.post("/auth/register", json=USER)
    assert registered.status_code == 201
    incorrect_login = client.post("/auth/login", json=USER_INCORRECT_PASSWORD)
    assert incorrect_login.status_code == 401
    assert incorrect_login.json() == {"detail":"Invalid email or password"}

@pytest.mark.parametrize("seconds, expected_code", [(-1, 401), (0, 401), (10, 200)])
def test_token_expiry(client, seconds, expected_code):
    registered = client.post("/auth/register", json=USER)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    payload = {
        "sub": USER["email"],
        "exp": datetime.now(timezone.utc) + timedelta(seconds=seconds)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    response = client.get("/profile/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == expected_code
    if expected_code == 401:
        assert response.json()["detail"] == "Invalid token"

def test_password_hash():
    hashed = hash_password(USER["password"])
    assert hashed != USER["password"]
    assert verify_password(USER["password"], hashed)
    assert not verify_password("wrong", hashed)

def test_login_and_profile(client):
    registered = client.post("/auth/register", json=USER)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    login = client.post("/auth/login", json=USER)
    assert login.status_code == 200
    token = login.json()["access_token"]
    profile = client.get("/profile/me", headers={"Authorization": f"Bearer {token}"})
    assert profile.status_code == 200
    assert profile.json() == registered.json()

def test_profile_requires_token(client):
    response = client.get("/profile/me")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}