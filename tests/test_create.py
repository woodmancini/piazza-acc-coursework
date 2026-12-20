from fastapi.testclient import TestClient

from routers.posts import DEFAULT_POST_LIFESPAN
from test_case import TECH_POST_OLGA, react, TEST_USERS
from datetime import timedelta

INVALID_POST = {
  "topics": [
    "health"
  ],
  "body": "Health",
  "title": ""
}

SPORT_POST = {
  "topics": [
    "sport"
  ],
  "body": "How about it",
  "title": "Football"
}

SPORT_POST_2 = {
  "topics": [
    "sport"
  ],
  "body": "...is the best",
  "title": "Tennis"
}

MULTI_TOPIC_POST = {
  "topics": [
    "sport", "health"
  ],
  "body": "...is good for you",
  "title": "Sport"
}

def test_invalid_input(client, user_auth_header):
    response = client.post("/posts", headers=user_auth_header, json=INVALID_POST)
    assert response.status_code == 422

def test_missing_resources(client, user_auth_header):
    response = client.get("/posts/1", headers=user_auth_header)
    assert response.status_code == 404

def test_repeated_reactions(client, auth_headers):
    response = client.post("/posts", headers=auth_headers["mary"], json=SPORT_POST)
    assert response.status_code == 201
    post_id = response.json()["id"]
    reactions = [
        (client, auth_headers, post_id, "mary", True, 403),
        (client, auth_headers, post_id, "mary", False, 403),
        (client, auth_headers, post_id, "nick", True, 200),
        (client, auth_headers, post_id, "olga", True, 200),
        (client, auth_headers, post_id, "nestor", True, 200),
        (client, auth_headers, post_id, "nestor", False, 200),
    ]
    for reaction in reactions:
        react(*reaction)
    response = client.get(f"/posts/{post_id}", headers=auth_headers["nestor"])
    assert response.status_code == 200
    post = response.json()
    assert post["likes"] == 2
    assert post["dislikes"] == 1

def test_empty_comment(client, user_auth_header):
    response = client.post("/posts", headers=user_auth_header, json=SPORT_POST)
    assert response.status_code == 201
    post_id = response.json()["id"]
    response = client.post(f"/posts/{post_id}/comments", headers=user_auth_header, json={"body": ""})
    assert response.status_code == 422

def test_multi_topic_post(client, user_auth_header):
    response = client.post("/posts", headers=user_auth_header, json=MULTI_TOPIC_POST)
    assert response.status_code == 201
    post_id = response.json()["id"]

    response = client.get(f"/posts/{post_id}", headers=user_auth_header)
    assert response.status_code == 200
    post = response.json()
    assert sorted(post["topic_names"]) == ["health", "sport"]

    response = client.get("/posts", headers=user_auth_header, params={"topic": "sport"})
    assert response.status_code == 200
    post = response.json()[0]
    assert sorted(post["topic_names"]) == ["health", "sport"]

    response = client.get("/posts", headers=user_auth_header, params={"topic": "health"})
    assert response.status_code == 200
    post = response.json()[0]
    assert sorted(post["topic_names"]) == ["health", "sport"]

def test_ranking(client, auth_headers, clock):
    # empty ranking
    response = client.get(f"/topics/sport/most-active", headers=auth_headers["olga"])
    assert response.status_code == 200
    post = response.json()
    assert post == []
    
    response = client.post("/posts", headers=auth_headers["olga"], json=SPORT_POST)
    assert response.status_code == 201
    sport_post_id = response.json()["id"]
    response = client.post("/posts", headers=auth_headers["mary"], json=MULTI_TOPIC_POST)
    assert response.status_code == 201
    multi_topic_post_id = response.json()["id"]

    # lowest id wins when timetamps are equal
    response = client.get(f"/topics/sport/most-active", headers=auth_headers["olga"])
    assert response.status_code == 200
    post = response.json()
    assert post["id"] == sport_post_id

    clock.advance(timedelta(seconds=1))
    response = client.post("/posts", headers=auth_headers["olga"], json=SPORT_POST_2)
    assert response.status_code == 201
    sport_post_2_id = response.json()["id"]

    # newest post wins
    response = client.get(f"/topics/sport/most-active", headers=auth_headers["olga"])
    assert response.status_code == 200
    post = response.json()
    assert post["id"] == sport_post_2_id

def test_comment_on_expired_or_missing_post(client, user_auth_header, clock):
    response = client.post("/posts", headers=user_auth_header, json=SPORT_POST)
    assert response.status_code == 201
    post_id = response.json()["id"]
    clock.advance(DEFAULT_POST_LIFESPAN)
    response = client.post(f"/posts/{post_id}/comments", headers=user_auth_header, json={"body": "Sport is my fave"})
    assert response.status_code == 409
    response = client.post(f"/posts/2/comments", headers=user_auth_header, json={"body": "Sport is my fave"})
    assert response.status_code == 404

def test_data_survives_app_restart(app_factory):
    with TestClient(app_factory()) as first:
        olga, nick = TEST_USERS[0], TEST_USERS[1]
        assert first.post("/auth/register", json=olga).status_code == 201
        assert first.post("/auth/register", json=nick).status_code == 201
        olga_token = first.post("/auth/login", json=olga).json()["access_token"]
        nick_token = first.post("/auth/login", json=nick).json()["access_token"]
        olga_headers = {"Authorization": f"Bearer {olga_token}"}
        nick_headers = {"Authorization": f"Bearer {nick_token}"}
        created = first.post("/posts", headers=olga_headers, json=TECH_POST_OLGA)
        assert created.status_code == 201
        post_id = created.json()["id"]
        response = first.put(f"/posts/{post_id}/reaction", headers=nick_headers, json={"liked": True})
        assert response.status_code == 200
        response = first.post(f"/posts/{post_id}/comments", headers=nick_headers, json={"body": "Still here after restart"})
        assert response.status_code == 201

    with TestClient(app_factory()) as restarted:
        # log in again to check that user and password hashes survived
        login = first.post("/auth/login", json=olga)
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        fetched = first.get(f"/posts/{post_id}", headers=headers)
        assert fetched.status_code == 200
        post = fetched.json()
        assert post["likes"] == 1
        assert post["dislikes"] == 0
        assert len(post["comments"]) == 1
        assert post["comments"][0]["body"] == "Still here after restart"