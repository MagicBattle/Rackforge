from ipaddress import IPv4Address
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Port(BaseModel):
    name: str
    vlan: int = Field(ge=1, le=4094)  # valid vlan ids are 1-4094
    description: str = ""


class Device(BaseModel):
    hostname: str
    role: Literal["spine", "leaf"]
    mgmt_ip: IPv4Address
    ports: list[Port] = []

    @field_validator("ports")
    @classmethod
    def no_duplicate_ports(cls, ports):
        names = [p.name for p in ports]
        if len(names) != len(set(names)):
            raise ValueError("same port name used twice on one device")
        return ports


class Rack(BaseModel):
    name: str
    site: str
    devices: list[Device]

    @field_validator("devices")
    @classmethod
    def no_duplicate_devices(cls, devices):
        hostnames = [d.hostname for d in devices]
        if len(hostnames) != len(set(hostnames)):
            raise ValueError("same hostname used twice in one rack")

        ips = [d.mgmt_ip for d in devices]
        if len(ips) != len(set(ips)):
            raise ValueError("two devices have the same mgmt ip")
        return devices

    def get_device(self, hostname):
        for d in self.devices:
            if d.hostname == hostname:
                return d
        return None
