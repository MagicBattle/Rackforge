import pytest
from fastapi.testclient import TestClient

from rackforge import api
from rackforge.loader import load_rack


@pytest.fixture
def client(tmp_path, monkeypatch):
    # every test gets its own empty database
    monkeypatch.setattr(api, "DB_PATH", str(tmp_path / "test.db"))
    return TestClient(api.app)


def rack_json():
    rack = load_rack("racks/rack-a1.yaml")
    return rack.model_dump(mode="json")  # mode="json" turns the ip objects into strings


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_rack(client):
    resp = client.post("/racks", json=rack_json())
    assert resp.status_code == 201
    assert resp.json() == {"name": "rack-a1", "devices": 3}


def test_create_same_rack_twice(client):
    client.post("/racks", json=rack_json())
    resp = client.post("/racks", json=rack_json())
    assert resp.status_code == 409


def test_create_bad_rack(client):
    data = rack_json()
    data["devices"][0]["ports"][0]["vlan"] = 9999
    resp = client.post("/racks", json=data)
    assert resp.status_code == 422


def test_list_racks(client):
    assert client.get("/racks").json() == []
    client.post("/racks", json=rack_json())
    racks = client.get("/racks").json()
    assert [r["name"] for r in racks] == ["rack-a1"]


def test_get_rack(client):
    client.post("/racks", json=rack_json())
    resp = client.get("/racks/rack-a1")
    assert resp.status_code == 200
    assert resp.json() == rack_json()


def test_get_missing_rack(client):
    assert client.get("/racks/nope").status_code == 404


def test_get_device_config(client):
    client.post("/racks", json=rack_json())
    resp = client.get("/racks/rack-a1/devices/leaf-01/config")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/plain")
    assert "hostname leaf-01" in resp.text
    assert "switchport access vlan 100" in resp.text


def test_config_for_missing_device(client):
    client.post("/racks", json=rack_json())
    assert client.get("/racks/rack-a1/devices/leaf-99/config").status_code == 404


def test_drift_check(client):
    client.post("/racks", json=rack_json())
    with open("running/leaf-01.cfg") as f:
        running = f.read()
    resp = client.post("/racks/rack-a1/devices/leaf-01/drift", content=running)
    assert resp.status_code == 200
    report = resp.json()
    assert report["has_drift"] is True
    assert "switchport access vlan 100" in report["missing"]
    assert "switchport access vlan 200" in report["extra"]


def test_no_drift_when_running_matches(client):
    client.post("/racks", json=rack_json())
    intended = client.get("/racks/rack-a1/devices/leaf-01/config").text
    resp = client.post("/racks/rack-a1/devices/leaf-01/drift", content=intended)
    assert resp.json() == {"has_drift": False, "missing": [], "extra": []}


def test_drift_for_missing_device(client):
    client.post("/racks", json=rack_json())
    resp = client.post("/racks/rack-a1/devices/leaf-99/drift", content="hostname leaf-99")
    assert resp.status_code == 404
