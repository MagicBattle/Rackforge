from rackforge.loader import load_rack
from rackforge.models import Device
from rackforge.render import render_device, render_rack


def get_rack():
    return load_rack("racks/rack-a1.yaml")


def test_render_rack_has_every_device():
    configs = render_rack(get_rack())
    assert sorted(configs) == ["leaf-01", "leaf-02", "spine-01"]


def test_hostname_and_mgmt_ip():
    rack = get_rack()
    config = render_device(rack.get_device("leaf-01"), rack)
    assert "hostname leaf-01" in config
    assert "ip address 10.0.0.11/24" in config


def test_ports_get_description_and_vlan():
    rack = get_rack()
    config = render_device(rack.get_device("leaf-01"), rack)
    assert "interface eth10" in config
    assert "description web-01" in config
    assert "switchport access vlan 100" in config


def test_vlan_list_has_no_duplicates():
    rack = get_rack()
    config = render_device(rack.get_device("spine-01"), rack)
    # both spine ports are vlan 10, it should only show up once
    assert config.splitlines().count("vlan 10") == 1


def test_spine_and_leaf_stp_priority():
    rack = get_rack()
    spine = render_device(rack.get_device("spine-01"), rack)
    leaf = render_device(rack.get_device("leaf-02"), rack)
    assert "priority 4096" in spine
    assert "priority 32768" in leaf


def test_port_without_description():
    rack = get_rack()
    device = Device(
        hostname="leaf-09",
        role="leaf",
        mgmt_ip="10.0.0.19",
        ports=[{"name": "eth5", "vlan": 300}],
    )
    config = render_device(device, rack)
    assert "interface eth5" in config
    assert "description" not in config
