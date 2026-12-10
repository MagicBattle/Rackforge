from pathlib import Path

from rackforge.drift import check_drift
from rackforge.loader import load_rack
from rackforge.render import render_device

CONFIG = """hostname leaf-01
!
interface eth10
  switchport access vlan 100
"""


def test_same_config_has_no_drift():
    report = check_drift(CONFIG, CONFIG)
    assert report == {"has_drift": False, "missing": [], "extra": []}


def test_blank_lines_and_whitespace_dont_count():
    running = "\n\nhostname leaf-01   \n\ninterface eth10\n    switchport access vlan 100\n"
    assert check_drift(CONFIG, running)["has_drift"] is False


def test_comment_lines_dont_count():
    running = "! saved yesterday\n" + CONFIG
    assert check_drift(CONFIG, running)["has_drift"] is False


def test_wrong_vlan():
    running = CONFIG.replace("vlan 100", "vlan 200")
    report = check_drift(CONFIG, running)
    assert report["has_drift"] is True
    assert report["missing"] == ["switchport access vlan 100"]
    assert report["extra"] == ["switchport access vlan 200"]


def test_missing_line():
    running = "hostname leaf-01\ninterface eth10\n"
    report = check_drift(CONFIG, running)
    assert report["missing"] == ["switchport access vlan 100"]
    assert report["extra"] == []


def test_sample_running_config():
    # the sample in running/ has eth10 moved to vlan 200 by hand
    rack = load_rack("racks/rack-a1.yaml")
    intended = render_device(rack.get_device("leaf-01"), rack)
    running = Path("running/leaf-01.cfg").read_text()

    report = check_drift(intended, running)
    assert report["has_drift"] is True
    assert report["missing"] == ["switchport access vlan 100"]
    assert report["extra"] == ["vlan 200", "switchport access vlan 200"]
