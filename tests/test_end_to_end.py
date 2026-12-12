import pytest
from fastapi.testclient import TestClient

from rackforge import api
from rackforge.loader import load_rack


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "DB_PATH", str(tmp_path / "test.db"))
    return TestClient(api.app)


def test_fresh_rack_has_no_drift(client):
    # yaml -> api -> database -> config, then pretend every switch is running that config
    rack = load_rack("racks/rack-a1.yaml")
    assert client.post("/racks", json=rack.model_dump(mode="json")).status_code == 201

    for device in rack.devices:
        url = f"/racks/rack-a1/devices/{device.hostname}"
        config = client.get(f"{url}/config").text
        assert f"hostname {device.hostname}" in config

        report = client.post(f"{url}/drift", content=config).json()
        assert report["has_drift"] is False


def test_someone_changes_a_vlan_by_hand(client):
    rack = load_rack("racks/rack-a1.yaml")
    client.post("/racks", json=rack.model_dump(mode="json"))
    url = "/racks/rack-a1/devices/leaf-02"

    good = client.get(f"{url}/config").text
    bad = good.replace("switchport access vlan 200", "switchport access vlan 300")
    report = client.post(f"{url}/drift", content=bad).json()
    assert report["missing"] == ["switchport access vlan 200"]
    assert report["extra"] == ["switchport access vlan 300"]

    # putting the right config back clears it
    assert client.post(f"{url}/drift", content=good).json()["has_drift"] is False
