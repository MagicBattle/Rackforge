import pytest

from rackforge import db
from rackforge.loader import load_rack


def test_save_and_get_back(tmp_path):
    db_path = tmp_path / "test.db"
    rack = load_rack("racks/rack-a1.yaml")
    db.save_rack(rack, db_path)

    # should come back exactly the same as what went in
    assert db.get_rack("rack-a1", db_path) == rack


def test_get_missing_rack(tmp_path):
    assert db.get_rack("nope", tmp_path / "test.db") is None


def test_save_twice_fails(tmp_path):
    db_path = tmp_path / "test.db"
    rack = load_rack("racks/rack-a1.yaml")
    db.save_rack(rack, db_path)
    with pytest.raises(ValueError):
        db.save_rack(rack, db_path)


def test_list_racks(tmp_path):
    db_path = tmp_path / "test.db"
    assert db.list_racks(db_path) == []

    db.save_rack(load_rack("racks/rack-a1.yaml"), db_path)
    assert db.list_racks(db_path) == [{"name": "rack-a1", "site": "sac-lab", "device_count": 3}]
