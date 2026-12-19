from routers.posts import DEFAULT_POST_LIFESPAN

from datetime import timedelta

TECH_POST_OLGA = {
  "topics": [
    "tech"
  ],
  "body": "...and I love tech",
  "title": "I'm Olga"
}

TECH_POST_OLGA_WITH_EXPIRY = {
  "topics": [
    "tech"
  ],
  "body": "...and I love tech",
  "title": "I'm Olga",
  "expires_at": ""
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

def react(client, auth_headers, post_id, user, liked, expected_code):
    response = client.put(f"/posts/{post_id}/reaction", headers=auth_headers[user], json={"liked": liked})
    assert response.status_code == expected_code

def all_test_cases(client, clock, auth_headers):
    
    # Olga, Nick, Mary and Nestor register successfully - happens in auth_headers fixture

    # Olga’s request without a token is rejected
    response = client.post("/posts", json=TECH_POST_OLGA)
    assert response.status_code == 401

    # Olga creates a Tech post with an expiry timestamp
    expiry = clock() + timedelta(minutes=30)
    TECH_POST_OLGA_WITH_EXPIRY["expires_at"] = expiry.isoformat()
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

    # Nick and Olga like Mary’s post
    # Nestor likes Nick’s post and dislikes Mary’s post
    # Mary’s attempt to like her own post is rejected
    reactions = [
        (client, auth_headers, mary_post_id, "nick", True, 200),

        # Test that repeated action doesn't increase count
        (client, auth_headers, mary_post_id, "nick", True, 200),
        (client, auth_headers, mary_post_id, "olga", True, 200),
        (client, auth_headers, nick_post_id, "nestor", True, 200),
        (client, auth_headers, mary_post_id, "nestor", False, 200),
        (client, auth_headers, mary_post_id, "mary", True, 403)
    ]

    for reaction in reactions:
        # unpack tuple into args
        react(*reaction)

    # Counts show Mary with two likes and one dislike, and Nick with one like
    response = client.get(f"/posts/{mary_post_id}", headers=auth_headers["nestor"])
    assert response.status_code == 200
    post = response.json()
    assert post["likes"] == 2 and post["dislikes"] == 1
    response = client.get(f"posts/{nick_post_id}", headers=auth_headers["nestor"])
    assert response.status_code == 200
    post = response.json()
    assert post["likes"] == 1 and post["dislikes"] == 0

    # Nick and Olga each add at least two comments to Mary’s post
    for comment in COMMENTS:
        response = client.post(f"/posts/{mary_post_id}/comments", headers=auth_headers["nick"], json={"body": comment})
        assert response.status_code == 201
        response = client.post(f"posts/{mary_post_id}/comments", headers=auth_headers["olga"], json={"body": comment})
        assert response.status_code == 201

    # Browsing returns the correct reaction counts and comments
    response = client.get(f"/posts/{mary_post_id}", headers=auth_headers["nestor"])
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
    response = client.post(f"/posts/{nestor_post_id}/comments", headers=auth_headers["mary"], json={"body": "Can't put a price on health"})
    assert response.status_code == 201

    # Mary’s attempted reaction after its expiry is rejected
    # On boundary:
    clock.advance(DEFAULT_POST_LIFESPAN)
    react(client, auth_headers, nestor_post_id, "mary", True, 409)

    # Right before:
    clock.advance(timedelta(seconds=-1))
    react(client, auth_headers, nestor_post_id, "mary", True, 200)

    # Right after:
    clock.advance(timedelta(seconds=2))
    react(client, auth_headers, nestor_post_id, "mary", True, 409)

    # The expired Health post remains readable with its existing comment
    response = client.get(f"/posts/{nestor_post_id}", headers=auth_headers["nestor"])
    assert response.status_code == 200
    post = response.json()
    assert len(post["comments"]) == 1

    # Expired-post browsing for Sport returns an empty list when none exist
    response = client.get("/posts", headers=auth_headers["olga"], params={"topic": "sport", "is_live": False})
    assert response.status_code == 200
    assert response.json() == []

    # Mary’s post is the most-active Tech post while the relevant Tech posts remain live
    # Rewind the clock to starting value:
    clock.advance(-DEFAULT_POST_LIFESPAN)
    response = client.get(f"/topics/tech/most-active", headers=auth_headers["olga"])
    assert response.status_code == 200
    post = response.json()
    assert post["id"] == mary_post_id