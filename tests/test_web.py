from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_homepage():
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "Make every link count" in r.text

def test_dashboard():
    r = client.get("/dashboard/google-test")
    assert r.status_code == 200
    assert "Click activity" in r.text

def test_alias_length_matches_database():
    r = client.post("/shorten", json={"url": "https://example.com", "alias": "a" * 21})
    assert r.status_code == 422

def test_dashboard_alias_reserved():
    r = client.post("/shorten", json={"url": "https://example.com", "alias": "dashboard"})
    assert r.status_code == 422
