import pytest
from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "test.db"))
    app.config["TESTING"] = True
    return app.test_client()


STUDENT = {"name": "Ali Khan", "email": "ali@example.com", "course": "BSE", "age": 21}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_add_student(client):
    r = client.post("/api/students", json=STUDENT)
    assert r.status_code == 201
    assert r.get_json()["name"] == "Ali Khan"


def test_view_all_students(client):
    client.post("/api/students", json=STUDENT)
    client.post("/api/students", json={**STUDENT, "email": "sara@example.com", "name": "Sara"})
    r = client.get("/api/students")
    assert r.status_code == 200
    assert len(r.get_json()) == 2


def test_update_student(client):
    sid = client.post("/api/students", json=STUDENT).get_json()["id"]
    r = client.put(f"/api/students/{sid}", json={**STUDENT, "course": "CS", "age": 22})
    assert r.status_code == 200
    assert r.get_json()["course"] == "CS"
    assert r.get_json()["age"] == 22


def test_delete_student(client):
    sid = client.post("/api/students", json=STUDENT).get_json()["id"]
    assert client.delete(f"/api/students/{sid}").status_code == 200
    assert client.get(f"/api/students/{sid}").status_code == 404


def test_duplicate_email_rejected(client):
    client.post("/api/students", json=STUDENT)
    assert client.post("/api/students", json=STUDENT).status_code == 409


def test_missing_field_rejected(client):
    r = client.post("/api/students", json={"name": "NoEmail"})
    assert r.status_code == 400


def test_search_students(client):
    client.post("/api/students", json=STUDENT)
    client.post("/api/students", json={**STUDENT, "email": "sara@example.com", "name": "Sara"})
    r = client.get("/api/students?q=sara")
    assert r.status_code == 200
    assert len(r.get_json()) == 1
    assert r.get_json()[0]["name"] == "Sara"
