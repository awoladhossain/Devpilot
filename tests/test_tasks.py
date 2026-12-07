import pytest

pytestmark = pytest.mark.integration

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
TASKS = "/api/v1/tasks"
CREDS = {"email": "task@example.com", "password": "correct-horse-battery"}


def auth_header(client, email: str = CREDS["email"]) -> dict[str, str]:
    client.post(REGISTER, json={"email": email, "password": CREDS["password"]})
    token = client.post(LOGIN, data={"username": email, "password": CREDS["password"]}).json()[
        "access_token"
    ]
    return {"Authorization": f"Bearer {token}"}


def test_task_crud_and_completed_at(client) -> None:
    headers = auth_header(client)
    created = client.post(TASKS, json={"title": "Write migration"}, headers=headers)
    assert created.status_code == 201
    body = created.json()
    assert body["status"] == "todo"
    assert body["completed_at"] is None
    task_id = body["id"]

    listed = client.get(TASKS, headers=headers)
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [task_id]

    done = client.patch(TASKS + f"/{task_id}", json={"status": "done"}, headers=headers)
    assert done.status_code == 200
    assert done.json()["completed_at"] is not None

    reopened = client.patch(TASKS + f"/{task_id}", json={"status": "todo"}, headers=headers)
    assert reopened.status_code == 200
    assert reopened.json()["completed_at"] is None

    assert client.delete(TASKS + f"/{task_id}", headers=headers).status_code == 204
    missing = client.get(TASKS + f"/{task_id}", headers=headers)
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "not_found"


def test_other_user_cannot_read_task(client) -> None:
    owner = auth_header(client, "owner@example.com")
    other = auth_header(client, "other@example.com")
    task_id = client.post(TASKS, json={"title": "Private"}, headers=owner).json()["id"]
    response = client.get(TASKS + f"/{task_id}", headers=other)
    assert response.status_code == 404
