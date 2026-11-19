from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_rejects_userinfo_url() -> None:
    response = client.post("/links", json={"long_url": "https://good.com@evil.example.com"})

    assert response.status_code == 400
    assert "userinfo" in response.json()["detail"][0]["msg"]


def test_accepts_plain_https_url() -> None:
    response = client.post("/links", json={"long_url": "https://good.com"})

    assert response.status_code == 201
    assert response.json()["long_url"] == "https://good.com"


def test_ci_failure_drill() -> None:
    """Temporary failure used to verify CI prevents the Docker build."""
    assert False, "intentional CI verification failure"
