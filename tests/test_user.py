from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

users = [
    {"id": 1, "name": "Ivan Ivanov", "email": "i.i.ivanov@mail.com"},
    {"id": 2, "name": "Petr Petrov", "email": "p.p.petrov@mail.com"}
]

def test_get_existed_user():
    response = client.get(
        "/api/v1/user", params={"email": users[0]["email"]}
    )
    assert response.status_code == 200
    assert response.json() == users[0]

def test_get_unexisted_user():
    response = client.get(
        "/api/v1/user", params={"email": "unknown@mail.com"}
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}

def test_create_user_with_valid_email():
    email = "new.user@mail.com"
    client.delete("/api/v1/user", params={"email": email})
    response = client.post(
        "/api/v1/user",
        json={"name": "New User", "email": email}
    )
    assert response.status_code == 201
    assert isinstance(response.json(), int)
    get_response = client.get(
        "/api/v1/user", params={"email": email}
    )
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "New User"
    assert get_response.json()["email"] == email
    client.delete("/api/v1/user", params={"email": email})

def test_create_user_with_invalid_email():
    response = client.post(
        "/api/v1/user",
        json={"name": "Another User", "email": users[0]["email"]}
    )
    assert response.status_code == 409
    assert response.json() == {
        "detail": "User with this email already exists"
    }

def test_delete_user():
    email = "delete.me@mail.com"
    client.delete("/api/v1/user", params={"email": email})
    create_response = client.post(
        "/api/v1/user",
        json={"name": "Delete Me", "email": email}
    )
    assert create_response.status_code == 201
    delete_response = client.delete(
        "/api/v1/user", params={"email": email}
    )
    assert delete_response.status_code == 204
    get_response = client.get(
        "/api/v1/user", params={"email": email}
    )
    assert get_response.status_code == 404
    assert get_response.json() == {"detail": "User not found"}
