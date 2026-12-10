import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse

from rackforge import db
from rackforge.drift import check_drift
from rackforge.models import Rack
from rackforge.render import render_device

# tests swap this out for a temp file
DB_PATH = os.environ.get("RACKFORGE_DB", "rackforge.db")

app = FastAPI(title="rackforge")


def get_rack_or_404(name):
    rack = db.get_rack(name, DB_PATH)
    if rack is None:
        raise HTTPException(status_code=404, detail=f"rack {name} not found")
    return rack


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/racks", status_code=201)
def create_rack(rack: Rack):
    # fastapi already ran the pydantic checks by the time we get here
    try:
        db.save_rack(rack, DB_PATH)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return {"name": rack.name, "devices": len(rack.devices)}


@app.get("/racks")
def list_racks():
    return db.list_racks(DB_PATH)


@app.get("/racks/{name}")
def get_rack(name: str):
    return get_rack_or_404(name)


def get_device_or_404(rack, hostname):
    device = rack.get_device(hostname)
    if device is None:
        raise HTTPException(status_code=404, detail=f"device {hostname} not in rack {rack.name}")
    return device


@app.get("/racks/{name}/devices/{hostname}/config", response_class=PlainTextResponse)
def get_device_config(name: str, hostname: str):
    rack = get_rack_or_404(name)
    device = get_device_or_404(rack, hostname)
    return render_device(device, rack)


@app.post("/racks/{name}/devices/{hostname}/drift")
async def check_device_drift(name: str, hostname: str, request: Request):
    # the body is just the running config pasted in as plain text
    running = (await request.body()).decode()
    rack = get_rack_or_404(name)
    device = get_device_or_404(rack, hostname)
    intended = render_device(device, rack)
    return check_drift(intended, running)
