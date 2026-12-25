from fastapi.testclient import TestClient

from app import db
from app.main import app


def test_backend_pages_and_api_routers_are_mounted(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "streamlit-test.db")

    with TestClient(app, root_path="/backend", follow_redirects=False) as client:
        signup = client.get("/signup")
        login = client.get("/login")
        dashboard = client.get("/dashboard")

    assert signup.status_code == 200
    assert 'content="/backend"' in signup.text
    assert 'src="/backend/static/auth.js' in signup.text
    assert login.status_code == 200
    assert dashboard.status_code == 302
    assert dashboard.headers["location"] == "/backend/login"

    registered_routes = {
        route.path for route in app.routes if getattr(route, "path", None)
    }
    assert {
        "/api/resumes/analyze",
        "/api/interviews",
        "/api/results/{session_id}",
    } <= registered_routes
