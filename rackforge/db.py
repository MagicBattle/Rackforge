import sqlite3

from rackforge.models import Rack

SCHEMA = """
CREATE TABLE IF NOT EXISTS racks (
    name TEXT PRIMARY KEY,
    site TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY,
    rack_name TEXT NOT NULL REFERENCES racks(name),
    hostname TEXT NOT NULL,
    role TEXT NOT NULL,
    mgmt_ip TEXT NOT NULL,
    UNIQUE (rack_name, hostname)
);

CREATE TABLE IF NOT EXISTS ports (
    id INTEGER PRIMARY KEY,
    device_id INTEGER NOT NULL REFERENCES devices(id),
    name TEXT NOT NULL,
    vlan INTEGER NOT NULL,
    description TEXT NOT NULL DEFAULT ''
);
"""


def connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # lets me do row["name"] instead of row[0]
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)  # IF NOT EXISTS, so it's fine to run every time
    return conn


def save_rack(rack, db_path):
    conn = connect(db_path)
    try:
        existing = conn.execute("SELECT 1 FROM racks WHERE name = ?", (rack.name,)).fetchone()
        if existing:
            raise ValueError(f"rack {rack.name} already exists")

        # "with conn" = one transaction, so a half saved rack gets rolled back
        with conn:
            conn.execute("INSERT INTO racks (name, site) VALUES (?, ?)", (rack.name, rack.site))
            for d in rack.devices:
                cur = conn.execute(
                    "INSERT INTO devices (rack_name, hostname, role, mgmt_ip) VALUES (?, ?, ?, ?)",
                    (rack.name, d.hostname, d.role, str(d.mgmt_ip)),
                )
                device_id = cur.lastrowid
                for p in d.ports:
                    conn.execute(
                        "INSERT INTO ports (device_id, name, vlan, description) VALUES (?, ?, ?, ?)",
                        (device_id, p.name, p.vlan, p.description),
                    )
    finally:
        conn.close()


def get_rack(name, db_path):
    conn = connect(db_path)
    try:
        rack_row = conn.execute("SELECT name, site FROM racks WHERE name = ?", (name,)).fetchone()
        if rack_row is None:
            return None

        devices = []
        device_rows = conn.execute(
            "SELECT id, hostname, role, mgmt_ip FROM devices WHERE rack_name = ? ORDER BY id",
            (name,),
        ).fetchall()
        for d in device_rows:
            port_rows = conn.execute(
                "SELECT name, vlan, description FROM ports WHERE device_id = ? ORDER BY id",
                (d["id"],),
            ).fetchall()
            devices.append({
                "hostname": d["hostname"],
                "role": d["role"],
                "mgmt_ip": d["mgmt_ip"],
                "ports": [dict(p) for p in port_rows],
            })

        # build it back through pydantic so it gets validated again
        return Rack(name=rack_row["name"], site=rack_row["site"], devices=devices)
    finally:
        conn.close()


def list_racks(db_path):
    conn = connect(db_path)
    try:
        rows = conn.execute(
            """
            SELECT r.name, r.site, COUNT(d.id) AS device_count
            FROM racks r LEFT JOIN devices d ON d.rack_name = r.name
            GROUP BY r.name
            ORDER BY r.name
            """
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
