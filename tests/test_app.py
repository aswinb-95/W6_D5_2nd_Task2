import io
import pytest

from app.app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200


def test_invalid_file_upload(client):
    response = client.post(
        "/upload",
        data={
            "file": (
                io.BytesIO(b"sample data"),
                "customers.txt"
            )
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Only CSV files are allowed" in response.data


def test_crm_page(client):
    response = client.get("/crm")

    assert response.status_code == 200


def test_audit_page(client):
    response = client.get("/audit")

    assert response.status_code == 200