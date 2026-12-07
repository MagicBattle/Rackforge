from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from rackforge.loader import load_rack

TEMPLATE_DIR = Path(__file__).parent.parent / "templates"

# trim_blocks/lstrip_blocks stop the {% %} tags from leaving blank lines everywhere
# StrictUndefined makes a typo in the template blow up instead of printing nothing
env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    trim_blocks=True,
    lstrip_blocks=True,
    undefined=StrictUndefined,
)


def render_device(device, rack):
    template = env.get_template("switch.j2")
    vlans = sorted({p.vlan for p in device.ports})
    return template.render(device=device, rack=rack, vlans=vlans)


def render_rack(rack):
    configs = {}
    for device in rack.devices:
        configs[device.hostname] = render_device(device, rack)
    return configs


if __name__ == "__main__":
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else "racks/rack-a1.yaml"
    rack = load_rack(path)

    out_dir = Path("out") / rack.name
    out_dir.mkdir(parents=True, exist_ok=True)

    for hostname, config in render_rack(rack).items():
        cfg_file = out_dir / f"{hostname}.cfg"
        cfg_file.write_text(config)
        print(f"wrote {cfg_file}")
