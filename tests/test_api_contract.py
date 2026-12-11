"""Contract tests for the FastAPI REST API endpoints and OpenAPI schema."""
from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import app


def test_health_and_openapi_contract() -> None:
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        body = health.json()
        assert body["status"] == "ok"
        assert "embedding_backend" in body
        assert "database" in body

        spec = client.get("/openapi.json")
        assert spec.status_code == 200
        paths = spec.json().get("paths", {})
        for expected in ("/health", "/companies", "/config/scoring", "/datasets/preview"):
            assert expected in paths


def test_company_crud_and_not_found() -> None:
    with TestClient(app) as client:
        created = client.post("/companies", json={"name": "ContractTestCo", "industry": "SaaS"})
        assert created.status_code == 201
        cid = created.json()["id"]

        listed = client.get("/companies")
        assert listed.status_code == 200
        assert any(c["id"] == cid for c in listed.json())

        fetched = client.get(f"/companies/{cid}")
        assert fetched.status_code == 200
        assert fetched.json()["name"] == "ContractTestCo"

        deleted = client.delete(f"/companies/{cid}")
        assert deleted.status_code == 204

        missing = client.get(f"/companies/{cid}")
        assert missing.status_code == 404


def test_scoring_config_roundtrip() -> None:
    with TestClient(app) as client:
        res = client.get("/config/scoring")
        assert res.status_code == 200
        cfg = res.json()
        assert "min_score" in cfg
        assert "w_coverage" in cfg
