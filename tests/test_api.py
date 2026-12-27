import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.main import app
from backend.database import Base, get_db

fd, db_path = tempfile.mkstemp(suffix=".db")
os.close(fd)
os.remove(db_path)
engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_tables():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def register(email="a@x.com", password="secret123"):
    return client.post("/api/auth/register", json={"name": "Alice", "email": email, "password": password})


def login(email="a@x.com", password="secret123"):
    return client.post("/api/auth/login", json={"email": email, "password": password})


# --- Auth ---
def test_register_success():
    r = register()
    assert r.status_code == 201
    assert "hashed_password" not in r.json()


def test_register_duplicate():
    register()
    r = register()
    assert r.status_code == 400


def test_login_success():
    register()
    r = login()
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_invalid():
    register()
    r = login(password="wrong")
    assert r.status_code == 401


def test_me_valid():
    register()
    token = login().json()["access_token"]
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "a@x.com"


def test_me_no_token():
    r = client.get("/api/auth/me")
    assert r.status_code == 401


def test_me_invalid_token():
    r = client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401


# --- Profile & Questionnaire ---
def test_profile_get():
    register()
    token = login().json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r = client.get("/api/profile", headers=h)
    assert r.status_code == 200


def test_profile_update():
    register()
    token = login().json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r = client.put("/api/profile", headers=h, json={"skills": ["Python"], "education_level": "Bachelor"})
    assert r.status_code == 200
    assert r.json()["skills"] == ["Python"]


def test_questionnaire_get():
    r = client.get("/api/questionnaire")
    assert r.status_code == 200
    assert "interests" in r.json()


def test_questionnaire_submit():
    register()
    token = login().json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r = client.post("/api/questionnaire/submit", headers=h, json={"skills": ["Python"], "interests": ["Investigative"]})
    assert r.status_code == 200
    # persistence
    p = client.get("/api/profile", headers=h).json()
    assert "Python" in p["skills"]


def test_profile_unauth():
    r = client.get("/api/profile")
    assert r.status_code == 401


# --- Careers ---
def test_careers_list():
    r = client.get("/api/careers")
    assert r.status_code == 200
    assert "items" in r.json()
    assert r.json()["total"] > 0


def test_careers_pagination():
    r1 = client.get("/api/careers?skip=0&limit=5")
    r2 = client.get("/api/careers?skip=5&limit=5")
    assert r1.status_code == 200
    ids1 = [x["id"] for x in r1.json()["items"]]
    ids2 = [x["id"] for x in r2.json()["items"]]
    assert ids1 != ids2


def test_careers_search():
    r = client.get("/api/careers?q=Software")
    assert r.status_code == 200
    assert len(r.json()["items"]) >= 1


def test_careers_source_filter():
    r = client.get("/api/careers?source=ONET")
    assert r.status_code == 200
    assert all(x["source"] == "ONET" for x in r.json()["items"])


def test_career_detail():
    lst = client.get("/api/careers?limit=1").json()["items"]
    cid = lst[0]["id"]
    r = client.get(f"/api/careers/{cid}")
    assert r.status_code == 200
    assert r.json()["id"] == cid


def test_career_detail_invalid():
    r = client.get("/api/careers/DOES_NOT_EXIST")
    assert r.status_code == 404


# --- Recommendations ---
def test_recommendations_empty_profile():
    register(email="b@x.com")
    token = login(email="b@x.com").json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    r = client.post("/api/recommendations", headers=h, json={})
    assert r.status_code == 200
    assert "results" in r.json()


def test_recommendations_with_profile():
    register(email="c@x.com")
    token = login(email="c@x.com").json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    client.put("/api/profile", headers=h, json={"skills": ["Python"], "preferred_source": "ONET"})
    r = client.post("/api/recommendations", headers=h)
    assert r.status_code == 200
    res = r.json()["results"]
    assert len(res) > 0
    assert all(x["source"] == "ONET" for x in res)


def test_recommendations_history():
    register(email="d@x.com")
    token = login(email="d@x.com").json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    client.post("/api/recommendations", headers=h, json={})
    r = client.get("/api/recommendations/history", headers=h)
    assert r.status_code == 200
    assert len(r.json()["items"]) >= 1


def test_recommendations_ownership():
    register(email="e@x.com")
    register(email="f@x.com")
    t1 = login(email="e@x.com").json()["access_token"]
    t2 = login(email="f@x.com").json()["access_token"]
    client.post("/api/recommendations", headers={"Authorization": f"Bearer {t1}"}, json={})
    r = client.get("/api/recommendations/history", headers={"Authorization": f"Bearer {t2}"})
    assert r.status_code == 200
    assert r.json()["items"] == []


# --- Pathways ---
def test_bfs_valid():
    g = None
    from backend.services.graph_service import get_graph
    g = get_graph()
    node = g.all_nodes()[0].id
    r = client.get(f"/api/pathways/bfs?start={node}")
    assert r.status_code == 200


def test_bfs_invalid():
    r = client.get("/api/pathways/bfs?start=NOPE")
    assert r.status_code == 404


def test_astar_valid():
    from backend.services.graph_service import get_graph
    g = get_graph()
    # find two connected nodes
    edges = g.all_edges()
    s = edges[0].source
    t = edges[0].target
    r = client.get(f"/api/pathways/astar?start={s}&goal={t}")
    assert r.status_code == 200


def test_astar_start_equals_goal():
    from backend.services.graph_service import get_graph
    g = get_graph()
    node = g.all_nodes()[0].id
    r = client.get(f"/api/pathways/astar?start={node}&goal={node}")
    assert r.status_code == 200


def test_astar_invalid():
    r = client.get("/api/pathways/astar?start=NOPE&goal=ALSO_NOPE")
    assert r.status_code == 404
PYEOF_PLACEHOLDER = None