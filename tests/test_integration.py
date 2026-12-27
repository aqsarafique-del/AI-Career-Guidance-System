import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.main import app
from backend.database import Base, get_db
from backend.services.graph_service import get_graph

fd, DB_PATH = tempfile.mkstemp(suffix=".db")
os.close(fd)
os.remove(DB_PATH)

engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def _override():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override


@pytest.fixture(autouse=True)
def clean():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def test_full_student_journey():
    c = TestClient(app)
    # register + login
    assert c.post("/api/auth/register", json={"name": "Jane", "email": "jane@x.com", "password": "secret123"}).status_code == 201
    token = c.post("/api/auth/login", json={"email": "jane@x.com", "password": "secret123"}).json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}

    # protected dashboard/me
    assert c.get("/api/auth/me", headers=h).status_code == 200
    assert c.get("/api/profile").status_code == 401

    # questionnaire submit + persistence
    q = {"education_level": "Bachelor", "academic_subjects": ["math"], "interests": ["Investigative"],
         "skills": ["Python"], "knowledge": ["Mathematics"], "abilities": ["Problem Solving"],
         "work_styles": ["Attention to Detail"], "preferred_source": "ONET"}
    assert c.post("/api/questionnaire/submit", json=q, headers=h).status_code == 200
    p = c.get("/api/profile", headers=h).json()
    assert p["skills"] == ["Python"]

    # recommendations
    r = c.post("/api/recommendations", headers=h)
    assert r.status_code == 200
    results = r.json()["results"]
    assert len(results) > 0
    assert all(0.0 <= x["score"] <= 1.0 for x in results)
    assert results[0]["score"] >= results[-1]["score"]

    # career detail + search
    cid = results[0]["career_id"]
    assert c.get(f"/api/careers/{cid}").status_code == 200
    assert c.get("/api/careers?q=Nonexistent").json()["items"] == []

    # bfs and astar
    g = get_graph()
    node = g.all_nodes()[0].id
    assert c.get(f"/api/pathways/bfs?start={node}").status_code == 200
    e = g.all_edges()[0]
    a = c.get(f"/api/pathways/astar?start={e.source}&goal={e.target}")
    assert a.status_code == 200
    # invalid
    assert c.get("/api/pathways/bfs?start=NOPE").status_code == 404
    assert c.get(f"/api/pathways/astar?start={e.source}&goal=NOPE").status_code == 404

    # history
    assert len(c.get("/api/recommendations/history", headers=h).json()["items"]) >= 1
