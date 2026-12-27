import json
import os
import tempfile
import pytest

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.main import app
from backend.database import Base, get_db
from backend.auth.security import hash_password
from backend.models.user import User
from backend.models.recommendation_history import RecommendationHistory

fd, DB_PATH = tempfile.mkstemp(suffix=".db")
os.close(fd)
os.remove(DB_PATH)
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def _override():
    db = Session()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override


@pytest.fixture(autouse=True)
def clean():
    app.dependency_overrides[get_db] = _override
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


ADMIN_PATHS = [
    "/api/admin/dashboard",
    "/api/admin/students",
    "/api/admin/students/2/profile",
    "/api/admin/recommendations",
    "/api/admin/reports/top-careers",
    "/api/admin/reports/activity",
    "/api/admin/reports/participation",
    "/api/admin/reports/distribution",
]


def seed_admin_and_student():
    db = Session()
    db.add(User(name="Admin", email="admin@x.com", hashed_password=hash_password("adminpass"), role="admin"))
    db.add(User(name="Student", email="student@x.com", hashed_password=hash_password("secret123"), role="student"))
    db.add(RecommendationHistory(user_id=2, result_data=json.dumps({"results": [{"career_id": "ONET:1", "career_title": "Test", "score": 0.5}]})))
    db.commit()
    return db.query(User).filter(User.email == "admin@x.com").first().id, db.query(User).filter(User.email == "student@x.com").first().id


def make_tokens():
    c = TestClient(app)
    at = c.post("/api/auth/login", json={"email": "admin@x.com", "password": "adminpass"}).json()["access_token"]
    st = c.post("/api/auth/login", json={"email": "student@x.com", "password": "secret123"}).json()["access_token"]
    return at, st


def make_admin():
    db = Session()
    db.add(User(name="Admin", email="admin@x.com", hashed_password=hash_password("adminpass"), role="admin"))
    db.commit()
    db.close()


def token():
    c = TestClient(app)
    return c.post("/api/auth/login", json={"email": "admin@x.com", "password": "adminpass"}).json()["access_token"]


def test_registration_forces_student():
    c = TestClient(app)
    r = c.post("/api/auth/register", json={"name": "X", "email": "x@x.com", "password": "secret123", "role": "admin"})
    assert r.status_code == 201
    assert r.json()["role"] == "student"


def test_admin_bootstrap_no_password_leak():
    make_admin()
    db = Session()
    db.add(User(name="A", email="a@x.com", hashed_password=hash_password("adminpass"), role="admin"))
    db.commit(); db.close()
    t = token()
    c = TestClient(app)
    r = c.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {t}"})
    assert r.status_code == 200
    assert "hashed_password" not in r.text


def test_student_admin_denied():
    c = TestClient(app)
    c.post("/api/auth/register", json={"name": "S", "email": "s@x.com", "password": "secret123"})
    t = c.post("/api/auth/login", json={"email": "s@x.com", "password": "secret123"}).json()["access_token"]
    assert c.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {t}"}).status_code == 403
    assert c.get("/api/admin/students", headers={"Authorization": f"Bearer {t}"}).status_code == 403
    assert c.get("/api/admin/reports/top-careers", headers={"Authorization": f"Bearer {t}"}).status_code == 403


def test_admin_endpoints():
    make_admin()
    db = Session()
    db.add(User(name="Student", email="student@x.com", hashed_password="h", role="student"))
    db.commit(); db.close()
    c = TestClient(app)
    t = token()
    h = {"Authorization": f"Bearer {t}"}
    assert c.get("/api/admin/dashboard", headers=h).status_code == 200
    assert c.get("/api/admin/students", headers=h).status_code == 200
    assert c.get("/api/admin/students/2/profile", headers=h).status_code == 200
    assert c.get("/api/admin/recommendations", headers=h).status_code == 200
    assert c.get("/api/admin/reports/top-careers", headers=h).status_code == 200
    assert c.get("/api/admin/reports/activity", headers=h).status_code == 200
    assert c.get("/api/admin/reports/participation", headers=h).status_code == 200
    assert c.get("/api/admin/reports/distribution", headers=h).status_code == 200


def test_admin_invalid_pagination():
    make_admin()
    c = TestClient(app)
    t = token()
    h = {"Authorization": f"Bearer {t}"}
    assert c.get("/api/admin/students?limit=0", headers=h).status_code == 422
    assert c.get("/api/admin/students/999/profile", headers=h).status_code == 404


@pytest.mark.parametrize("path", ADMIN_PATHS)
def test_student_forbidden_all_endpoints(path):
    seed_admin_and_student()
    _, st = make_tokens()
    assert TestClient(app).get(path, headers={"Authorization": f"Bearer {st}"}).status_code == 403


@pytest.mark.parametrize("path", ADMIN_PATHS)
def test_unauthenticated_401_all_endpoints(path):
    assert TestClient(app).get(path).status_code == 401


@pytest.mark.parametrize("path", ADMIN_PATHS)
def test_admin_allowed_all_endpoints(path):
    seed_admin_and_student()
    admin_id, _ = None, None
    admin_token, _ = make_tokens()
    r = TestClient(app).get(path, headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200, path
