import pytest
from pydantic import ValidationError

from rackforge.loader import load_rack
from rackforge.models import Device, Port, Rack


def make_device(hostname="leaf-01", ip="10.0.0.11", ports=None):
    return {
        "hostname": hostname,
        "role": "leaf",
        "mgmt_ip": ip,
        "ports": ports or [],
    }


def test_load_sample_rack():
    rack = load_rack("racks/rack-a1.yaml")
    assert rack.name == "rack-a1"
    assert len(rack.devices) == 3
    assert rack.get_device("spine-01").role == "spine"


def test_get_device_missing():
    rack = load_rack("racks/rack-a1.yaml")
    assert rack.get_device("nope") is None


def test_bad_vlan():
    with pytest.raises(ValidationError):
        Port(name="eth1", vlan=5000)


def test_bad_ip():
    with pytest.raises(ValidationError):
        Device(**make_device(ip="10.0.0.999"))


def test_bad_role():
    data = make_device()
    data["role"] = "router"
    with pytest.raises(ValidationError):
        Device(**data)


def test_duplicate_port_names():
    ports = [{"name": "eth1", "vlan": 10}, {"name": "eth1", "vlan": 20}]
    with pytest.raises(ValidationError):
        Device(**make_device(ports=ports))


def test_duplicate_hostnames():
    with pytest.raises(ValidationError):
        Rack(
            name="r1",
            site="lab",
            devices=[make_device(ip="10.0.0.1"), make_device(ip="10.0.0.2")],
        )


def test_duplicate_mgmt_ip():
    with pytest.raises(ValidationError):
        Rack(
            name="r1",
            site="lab",
            devices=[make_device("leaf-01"), make_device("leaf-02")],
        )
