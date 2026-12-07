from pathlib import Path

import yaml

from rackforge.models import Rack


def load_rack(path):
    text = Path(path).read_text()
    data = yaml.safe_load(text)
    return Rack(**data)


if __name__ == "__main__":
    rack = load_rack("racks/rack-a1.yaml")
    print(f"{rack.name} @ {rack.site}")
    for d in rack.devices:
        print(f"  {d.hostname:10} {d.role:6} {d.mgmt_ip}  ({len(d.ports)} ports)")
