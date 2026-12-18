#!/usr/bin/env python3
"""Ifa Binary – FastAPI backend. Educational only."""
from __future__ import annotations
import sys
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ifa_binary_core import (BITS_TO_ODU, PRINCIPAL_ODU, OduSign, cast_random, from_binary_string, make_odu, pattern_to_marks)
from instruments import cast_opele, draw_ikin, odu_from_marks
from sky import reading_for

app = FastAPI(title="Ifa Binary API", version="0.3.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class OduResponse(BaseModel):
    full_name: str
    right: int
    left: int
    right_name: str
    left_name: str
    is_meji: bool
    binary_8bit: str
    integer: int
    right_marks: str
    left_marks: str
    meaning_hint_right: Optional[str] = None
    meaning_hint_left: Optional[str] = None

class CastRequest(BaseModel):
    right: Optional[int] = Field(None, ge=0, le=15)
    left: Optional[int] = Field(None, ge=0, le=15)

class BinaryDecodeRequest(BaseModel):
    binary: str

class SkyRequest(BaseModel):
    name: str
    date: str
    time: str = "12:00"

def odu_to_response(odu: OduSign) -> OduResponse:
    r = BITS_TO_ODU.get(odu.right, {})
    l = BITS_TO_ODU.get(odu.left, {})
    return OduResponse(
        full_name=odu.full_name, right=odu.right, left=odu.left,
        right_name=odu.right_name, left_name=odu.left_name, is_meji=odu.is_meji,
        binary_8bit=odu.binary_8bit, integer=odu.integer,
        right_marks=pattern_to_marks(odu.right), left_marks=pattern_to_marks(odu.left),
        meaning_hint_right=r.get("meaning_hint"), meaning_hint_left=l.get("meaning_hint"),
    )

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Ifa Binary", "version": "0.3.0"}

@app.get("/api/meji")
def list_meji():
    return [{"bits": o["bits"], "binary": f"{o['bits']:04b}", "name": o["name"], "short": o["short"], "marks": pattern_to_marks(o["bits"]), "meaning_hint": o["meaning_hint"]} for o in PRINCIPAL_ODU]

@app.get("/api/cast")
def api_cast_random():
    return odu_to_response(cast_random())

@app.post("/api/cast")
def api_cast_specific(body: CastRequest):
    if body.right is None or body.left is None:
        raise HTTPException(400, "Both right and left (0-15) are required")
    try:
        return odu_to_response(make_odu(body.right, body.left))
    except ValueError as e:
        raise HTTPException(400, str(e)) from e

@app.get("/api/odu/{integer}")
def get_odu_by_integer(integer: int):
    if not 0 <= integer <= 255:
        raise HTTPException(400, "integer must be 0-255")
    return odu_to_response(make_odu((integer >> 4) & 0x0F, integer & 0x0F))

@app.post("/api/decode")
def decode_binary(body: BinaryDecodeRequest):
    try:
        return odu_to_response(from_binary_string(body.binary))
    except ValueError as e:
        raise HTTPException(400, str(e)) from e

@app.post("/api/opele")
def api_opele():
    marks = cast_opele()
    return {"marks": marks, "odu": odu_to_response(odu_from_marks(marks))}

@app.post("/api/ikin/draw")
def api_ikin_draw():
    result = draw_ikin()
    return {"remaining": result["remaining"], "mark": result["mark"], "kept": result["mark"] is not None}

@app.post("/api/sky")
def api_sky(body: SkyRequest):
    try:
        reading = reading_for(body.name, body.date, body.time)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    return {
        "name": reading.name, "moment_label": reading.moment_label,
        "sun_longitude": round(reading.sun_longitude, 2), "sun_sign": reading.sun_sign,
        "sun_degree": round(reading.sun_degree, 2), "sun_decan": reading.sun_decan,
        "moon_longitude": round(reading.moon_longitude, 2), "elongation": round(reading.elongation, 2),
        "phase_name": reading.phase_name, "name_index": reading.name_index,
        "solar_index": reading.solar_index, "lunar_index": reading.lunar_index,
        "left_index": reading.left_index, "odu": odu_to_response(reading.odu),
    }

@app.get("/api/info")
def info():
    return {"name": "Ifa Binary", "version": "0.3.0", "disclaimer": "Educational only. Not traditional consultation."}

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

@app.get("/")
def serve_index():
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return HTMLResponse("<h1>Frontend not found</h1>", status_code=404)

static_dir = FRONTEND_DIR / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
