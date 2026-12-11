"""API integration tests for FastAPI endpoints."""

from fastapi.testclient import TestClient

from minesweeper.api import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert len(data["presets"]) == 4
    assert {s["key"] for s in data["solvers"]} == {"csp", "minimal"}


def test_game_lifecycle_and_ai_step():
    create_resp = client.post("/api/games", json={"preset": "easy", "seed": 42, "solver": "csp"})
    assert create_resp.status_code == 200
    payload = create_resp.json()
    game_id = payload["gameId"]
    assert payload["game"]["status"] == "ready"

    step_resp = client.post(
        f"/api/games/{game_id}/ai-step",
        json={"solver": "csp", "steps": 25, "includeHeatmap": True},
    )
    assert step_resp.status_code == 200
    step_data = step_resp.json()
    assert step_data["game"]["status"] == "won"
    assert len(step_data["executedMoves"]) >= 1


def test_benchmark_endpoint():
    resp = client.post(
        "/api/benchmark",
        json={"preset": "beginner", "games": 5, "seed": 77},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["results"]) == 2
    assert {r["solver"] for r in data["results"]} == {"minimal", "csp"}
