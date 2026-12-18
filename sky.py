#!/usr/bin/env python3
"""
Name + birth-moment -> solar/lunar sectors -> Odu (study correspondence).

Not traditional Ifa. Not a destiny reading.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List

from ifa_binary_core import PRINCIPAL_ODU, make_odu, OduSign

SIGNS: List[str] = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

PHASES: List[str] = [
    "New Moon", "Waxing crescent", "First quarter", "Waxing gibbous",
    "Full Moon", "Waning gibbous", "Last quarter", "Waning crescent",
]


def _norm360(x: float) -> float:
    return ((x % 360) + 360) % 360


def _julian_date(dt: datetime) -> float:
    return dt.timestamp() / 86_400 + 2_440_587.5


def solar_longitude(dt: datetime) -> float:
    """Low-precision tropical solar longitude (Meeus)."""
    n = _julian_date(dt) - 2_451_545.0
    L = _norm360(280.46 + 0.9856474 * n)
    g = math.radians(_norm360(357.528 + 0.9856003 * n))
    return _norm360(L + 1.915 * math.sin(g) + 0.02 * math.sin(2 * g))


def lunar_longitude(dt: datetime) -> float:
    """Low-precision lunar ecliptic longitude."""
    n = _julian_date(dt) - 2_451_545.0
    lp = _norm360(218.316 + 13.176396 * n)
    m = math.radians(_norm360(134.963 + 13.064993 * n))
    return _norm360(lp + 6.289 * math.sin(m))


def name_index(name: str) -> int:
    letters = "".join(c for c in name.upper() if "A" <= c <= "Z")
    if not letters:
        raise ValueError("Enter a name that includes letters.")
    total = sum(ord(c) - 64 for c in letters)
    return total % 16


@dataclass
class SkyReading:
    name: str
    moment_label: str
    sun_longitude: float
    sun_sign: str
    sun_degree: float
    sun_decan: int
    moon_longitude: float
    elongation: float
    phase_name: str
    name_index: int
    solar_index: int
    lunar_index: int
    left_index: int
    odu: OduSign


def reading_for(name: str, iso_date: str, time: str = "12:00") -> SkyReading:
    """
    Right leg: Sun longitude in 16 equal 22.5 deg sectors -> principal by seniority.
    Left leg: (lunar elongation sector + name letter-sum) mod 16.
    Time is treated as UTC.
    """
    trimmed = name.strip()
    if not trimmed:
        raise ValueError("Enter a name.")
    if len(iso_date) != 10:
        raise ValueError("Choose a date of birth (YYYY-MM-DD).")
    clock = time if len(time) == 5 else "12:00"
    dt = datetime.fromisoformat(f"{iso_date}T{clock}:00").replace(tzinfo=timezone.utc)

    sun_lon = solar_longitude(dt)
    moon_lon = lunar_longitude(dt)
    elong = _norm360(moon_lon - sun_lon)
    sign_index = int(sun_lon // 30) % 12
    sun_degree = sun_lon % 30
    solar_index = int(sun_lon // 22.5) % 16
    lunar_index = int((elong / 360) * 16) % 16
    n_index = name_index(trimmed)
    left_index = (lunar_index + n_index) % 16

    right_bits = PRINCIPAL_ODU[solar_index]["bits"]
    left_bits = PRINCIPAL_ODU[left_index]["bits"]
    phase_fraction = elong / 360
    phase_name = PHASES[int(((phase_fraction + 1 / 16) % 1) * 8)]

    return SkyReading(
        name=trimmed,
        moment_label=f"{iso_date} {clock} UTC",
        sun_longitude=sun_lon,
        sun_sign=SIGNS[sign_index],
        sun_degree=sun_degree,
        sun_decan=int(sun_degree // 10) + 1,
        moon_longitude=moon_lon,
        elongation=elong,
        phase_name=phase_name,
        name_index=n_index,
        solar_index=solar_index,
        lunar_index=lunar_index,
        left_index=left_index,
        odu=make_odu(right_bits, left_bits),
    )
