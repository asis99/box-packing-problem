from fastapi.testclient import TestClient

from main import app
 
client = TestClient(app)  # Creating the client to start the mock API server

EXAMPLE = [
    {"id": 123, "width": 10, "height": 10, "length": 10, "weight": 5},
    {"id": 125, "width": 5, "height": 5, "length": 10, "weight": 10},
]


def test_example_payload():
    r = client.post("/pack", json=EXAMPLE)
    assert r.status_code == 200
    body = r.json()
    assert body["boxes_needed"] == 1
    assert body["boxes"][0]["package_ids"] == [123, 125]


def test_empty_list_rejected():
    assert client.post("/pack", json=[]).status_code == 422


def test_duplicate_ids_rejected():
    assert client.post("/pack", json=[EXAMPLE[0], EXAMPLE[0]]).status_code == 422


def test_non_positive_dimension_rejected():
    bad = [{**EXAMPLE[0], "width": 0}]
    assert client.post("/pack", json=bad).status_code == 422


def test_missing_field_rejected():
    bad = [{"id": 1, "width": 1, "height": 1, "length": 1}]
    assert client.post("/pack", json=bad).status_code == 422


def test_too_big_package_returns_422_with_id():
    big = [{"id": 9, "width": 999, "height": 999, "length": 999, "weight": 1}]
    r = client.post("/pack", json=big)
    assert r.status_code == 422 and "9" in r.json()["detail"]


def test_health():
    assert client.get("/health").json() == {"status": "ok"}
