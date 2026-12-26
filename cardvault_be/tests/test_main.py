from  fastapi.testclient import TestClient

from main import app 

client = TestClient(app)

'''
what is the best way of dong testing for the endpoints?




run the tests using cmd: uv run pytest tests/test_main.py from the root

'''

def test_health():
    response = client.get("/health")
    result = response.json()

    assert response.status_code == 200
    assert result["status"] == "healthy"

def test_readiness():
    response = client.get("/health/ready")
    result = response.json()

    assert response.status_code == 200
    assert result["status"] == "ready"
    assert result["checks"]["database"] == "ok"
    assert result["checks"]["redis"] == "ok"


def test_add_task():
    response = client.get("/tasks/add")
    result = response.json()

    assert response.status_code == 200
    assert result["task_id"] is not None
    # assert result["message"] == "Task submitted"

def test_slow_task():
    response = client.get("/tasks/slow")
    result = response.json()

    assert response.status_code == 200
    assert result["task_id"] is not None
    # assert result["message"] == "Slow task submitted"

