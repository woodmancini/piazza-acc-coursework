from security import hash_password, verify_password
from datetime import datetime, timedelta
from security import ALGORITHM, SECRET_KEY

import jwt
import pytest
from datetime import datetime, timedelta

USER = {"username": "testuser", "email": "testuser@example.com", "password": "password123"}
USER_INCORRECT_PASSWORD = {"username": "testuser", "email": "testuser@example.com", "password": "incorrect_password"}

# ranking ties and 
# empty ranking results.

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
    payload = {
        "sub": USER["email"],
        "exp": datetime.now() + timedelta(seconds=seconds)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    response = client.get("/posts", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == expected_code
    if expected_code == 401:
        assert response.json()["detail"] == "Invalid token"

def test_password_hash():
    hashed = hash_password(USER["password"])
    assert hashed != USER["password"]
    assert verify_password(USER["password"], hashed)
    assert not verify_password("wrong", hashed)

def test_login(client):
    registered = client.post("/auth/register", json=USER)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    login = client.post("/auth/login", json=USER)
    assert login.status_code == 200
    token = login.json()["access_token"]
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == "testuser@example.com"