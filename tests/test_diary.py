"""Функциональные и сквозные тесты API."""

import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

temp_dir = tempfile.TemporaryDirectory()
db_path = Path(temp_dir.name) / "test.db"

os.environ["DATABASE_URL"] = (
    f"sqlite+aiosqlite:///{db_path}"
)

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def authorize(client):
    from uuid import uuid4

    data = {
        "username": f"user_{uuid4().hex[:12]}",
        "password": "TestPassword123",
    }

    response = client.post("/auth/register", json=data)
    assert response.status_code in (200, 201)

    response = client.post("/auth/login", data=data)
    assert response.status_code == 200

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    assert client.get("/").status_code == 200


def test_unauthorized(client):
    assert client.get("/subjects").status_code == 401
    assert client.get("/grades").status_code == 401


def test_registration_validation(client):
    response = client.post(
        "/auth/register",
        json={"username": "a", "password": "123"},
    )
    assert response.status_code == 422


def test_wrong_password(client):
    response = client.post(
        "/auth/login",
        data={
            "username": "unknown_user",
            "password": "WrongPassword123",
        },
    )
    assert response.status_code == 401


def test_profile(client):
    headers = authorize(client)
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    assert "username" in response.json()


def test_subject_validation(client):
    headers = authorize(client)
    response = client.post(
        "/subjects",
        json={"name": ""},
        headers=headers,
    )
    assert response.status_code == 422


def test_missing_subject(client):
    headers = authorize(client)
    response = client.get(
        "/subjects/999999", headers=headers
    )
    assert response.status_code == 404


def test_missing_grade(client):
    headers = authorize(client)
    response = client.get(
        "/grades/999999", headers=headers
    )
    assert response.status_code == 404


def test_e2e_student_diary(client):
    """Полный сценарий работы электронного дневника."""

    headers = authorize(client)

    response = client.post(
        "/subjects",
        json={"name": "Python"},
        headers=headers,
    )
    assert response.status_code in (200, 201)
    subject_id = response.json()["id"]

    subject_url = f"/subjects/{subject_id}"

    assert client.get(
        "/subjects", headers=headers
    ).status_code == 200

    assert client.get(
        subject_url, headers=headers
    ).status_code == 200

    response = client.put(
        subject_url,
        json={"name": "Advanced Python"},
        headers=headers,
    )
    assert response.status_code == 200

    grade_data = {
        "subject_id": subject_id,
        "value": 8,
        "comment": "Homework",
    }

    response = client.post(
        "/grades",
        json=grade_data,
        headers=headers,
    )
    assert response.status_code in (200, 201)
    grade_id = response.json()["id"]
    grade_url = f"/grades/{grade_id}"

    assert client.get(
        "/grades", headers=headers
    ).status_code == 200

    assert client.get(
        grade_url, headers=headers
    ).status_code == 200

    grade_data["value"] = 10

    response = client.put(
        grade_url,
        json=grade_data,
        headers=headers,
    )
    assert response.status_code == 200

    response = client.get(
        "/statistics", headers=headers
    )
    assert response.status_code == 200
    assert response.json()["average"] == 10

    grade_data["value"] = 11

    response = client.post(
        "/grades",
        json=grade_data,
        headers=headers,
    )
    assert response.status_code == 422

    assert client.delete(
        grade_url, headers=headers
    ).status_code == 204

    assert client.get(
        grade_url, headers=headers
    ).status_code == 404

    assert client.delete(
        subject_url, headers=headers
    ).status_code == 204

    assert client.get(
        subject_url, headers=headers
    ).status_code == 404


def test_user_data_isolation(client):
    first = authorize(client)
    second = authorize(client)

    response = client.post(
        "/subjects",
        json={"name": "Private subject"},
        headers=first,
    )
    assert response.status_code in (200, 201)

    subject_id = response.json()["id"]

    response = client.get(
        f"/subjects/{subject_id}",
        headers=second,
    )
    assert response.status_code == 404
