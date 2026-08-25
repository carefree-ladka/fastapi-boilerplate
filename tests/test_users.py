from fastapi.testclient import TestClient

USERS_URL = "/api/v1/users"


def test_create_user(client: TestClient, user_payload: dict[str, str]) -> None:
    response = client.post(USERS_URL, json=user_payload)

    assert response.status_code == 201
    body = response.json()
    assert body["success"] is True
    assert body["message"] == "User created"
    assert body["data"]["email"] == user_payload["email"]
    assert body["data"]["id"] >= 1


def test_create_user_rejects_duplicate_email(
    client: TestClient, user_payload: dict[str, str]
) -> None:
    client.post(USERS_URL, json=user_payload)

    response = client.post(USERS_URL, json=user_payload)

    assert response.status_code == 409
    assert response.json()["success"] is False


def test_create_user_rejects_invalid_email(client: TestClient) -> None:
    response = client.post(USERS_URL, json={"name": "Pawan", "email": "not-an-email"})

    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert body["errors"][0]["field"] == "email"


def test_list_users(client: TestClient, user_payload: dict[str, str]) -> None:
    client.post(USERS_URL, json=user_payload)
    client.post(USERS_URL, json={"name": "Asha", "email": "asha@example.com"})

    response = client.get(USERS_URL)

    assert response.status_code == 200
    assert len(response.json()["data"]) == 2


def test_list_users_respects_limit(client: TestClient, user_payload: dict[str, str]) -> None:
    client.post(USERS_URL, json=user_payload)
    client.post(USERS_URL, json={"name": "Asha", "email": "asha@example.com"})

    response = client.get(USERS_URL, params={"limit": 1})

    assert response.status_code == 200
    assert len(response.json()["data"]) == 1


def test_get_user(client: TestClient, user_payload: dict[str, str]) -> None:
    created = client.post(USERS_URL, json=user_payload).json()["data"]

    response = client.get(f"{USERS_URL}/{created['id']}")

    assert response.status_code == 200
    assert response.json()["data"]["id"] == created["id"]


def test_get_missing_user_returns_404(client: TestClient) -> None:
    response = client.get(f"{USERS_URL}/9999")

    assert response.status_code == 404
    assert response.json()["success"] is False


def test_update_user(client: TestClient, user_payload: dict[str, str]) -> None:
    created = client.post(USERS_URL, json=user_payload).json()["data"]

    response = client.patch(f"{USERS_URL}/{created['id']}", json={"name": "Pawan Kumar"})

    assert response.status_code == 200
    assert response.json()["data"]["name"] == "Pawan Kumar"
    assert response.json()["data"]["email"] == user_payload["email"]


def test_delete_user(client: TestClient, user_payload: dict[str, str]) -> None:
    created = client.post(USERS_URL, json=user_payload).json()["data"]

    response = client.delete(f"{USERS_URL}/{created['id']}")

    assert response.status_code == 200
    assert client.get(f"{USERS_URL}/{created['id']}").status_code == 404
