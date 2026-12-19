"""The event each sync fires with every reading the scale sent.

The scale sends its whole stored history on every sync, often days after a
weighing. Sensors only show the newest reading, and Home Assistant stamps a
state with the moment it changes. The event passes on each reading with the
time the scale took it, so an automation can store it on its own date,
however late the sync.
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from .parser import UserMeasurement

EVENT_READINGS = "medisana_readings"


def readings_event(
    address: str, measurements: Iterable[UserMeasurement], now: int
) -> dict[str, Any]:
    """Return the event data for one sync, one entry per reading, oldest first.

    Readings without a timestamp or stamped after `now` cannot be placed in
    time, and readings without a weight are not weighings, so all three are
    left out. A reading the sync sent twice appears once.
    """
    unique = {
        (m.user_id, m.timestamp): m
        for m in measurements
        if 0 < m.timestamp <= now and m.weight_kg is not None
    }
    return {
        "address": address,
        "readings": [_reading(m) for _, m in sorted(unique.items(), key=lambda item: item[0][1])],
    }


def _reading(m: UserMeasurement) -> dict[str, Any]:
    return {
        "user_id": m.user_id,
        "timestamp": m.timestamp,
        "weight_kg": m.weight_kg,
        "bmi": round(m.bmi, 1) if m.bmi is not None else None,
        "fat_pct": m.fat_pct,
        "water_pct": m.water_pct,
        "muscle_pct": m.muscle_pct,
        "bone_pct": m.bone_pct,
    }
