from fastapi.testclient import TestClient

from app.main import app


def test_crud_and_filtering(tmp_path, monkeypatch):
    db_file = tmp_path / "test_tracker.db"
    monkeypatch.setenv("TRACKER_DB_PATH", str(db_file))

    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json() == {"status": "ok"}

        created = client.post(
            "/items",
            json={
                "title": "Daily Python Practice",
                "item_type": "habit",
                "priority": "high",
                "notes": "45 mins coding",
            },
        )
        assert created.status_code == 201
        item = created.json()
        item_id = item["id"]
        assert item["streak"] == 0

        completed = client.patch(f"/items/{item_id}", json={"status": "completed"})
        assert completed.status_code == 200
        assert completed.json()["status"] == "completed"
        assert completed.json()["streak"] == 1

        filtered = client.get("/items", params={"status": "completed", "priority": "high"})
        assert filtered.status_code == 200
        assert len(filtered.json()) == 1

        # Invalid priority should fail Pydantic validation (422)
        bad = client.post("/items", json={"title": "Bad", "priority": "urgent"})
        assert bad.status_code == 422

        deleted = client.delete(f"/items/{item_id}")
        assert deleted.status_code == 204
        assert client.get(f"/items/{item_id}").status_code == 404