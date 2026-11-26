import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index_page_has_clickable_endpoints(client):
    """Verify the frontend dashboard renders and exposes clickable API controls."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Service Status Dashboard" in html
    for endpoint in ("/api/health", "/api/version", "/api/environment", "/api/metrics"):
        assert f'href="{endpoint}"' in html
        assert f"fetchEndpoint('{endpoint}'" in html


def test_health_endpoint(client):
    """Verify /api/health returns 200 and expected keys."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert isinstance(data["uptime_seconds"], (int, float))


def test_version_endpoint(client):
    """Verify /api/version returns build metadata."""
    response = client.get("/api/version")
    assert response.status_code == 200
    data = response.get_json()
    assert "version" in data
    assert "git_commit" in data
    assert "python_version" in data


def test_environment_endpoint(client):
    """Verify /api/environment returns runtime configuration."""
    response = client.get("/api/environment")
    assert response.status_code == 200
    data = response.get_json()
    assert "environment" in data
    assert "hostname" in data
    assert data["port"] == 5000


def test_metrics_endpoint(client):
    """Verify /api/metrics returns system resource telemetry."""
    response = client.get("/api/metrics")
    assert response.status_code == 200
    data = response.get_json()
    assert "cpu_percent" in data
    assert "memory" in data
    assert "total_mb" in data["memory"]
    assert "disk_percent" in data
