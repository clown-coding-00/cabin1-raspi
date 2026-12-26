from __future__ import annotations
import csv
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any


def load_recent_sensor_history(cabin1_sensors, max_len = 100):
    """Load up to the most recent `limit` CSV readings into cabin1_sensors['sensor_history']."""
    print("Loading old data from csv")
    current = datetime.now()
    csv_file_name=f"logs/sensor-data-{current.day}-{current.month}-{current.year}.csv"
    csv_path = Path(csv_file_name)
    print(f"CSV path {csv_path}")

    if not csv_path.exists():
        cabin1_sensors.setdefault("sensor_history", [{}])
        return cabin1_sensors["sensor_history"]

    recent_rows: deque[dict[str, str]] = deque(maxlen=max_len)
    with csv_path.open(mode="r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            recent_rows.append(row)

    parsed_readings: list[dict[str, Any]] = []
    print(f"parsing old data len {len(recent_rows)}")
    for row in recent_rows:
        parsed_readings.append(
            {
                "Basement": float(row["Basement"]),
                "Cabin": float(row["Cabin"]),
                "Humidity": float(row["Humidity"]),
                "Pressure": float(row["Pressure"]),
                "Stove": float(row["Stove"]),
                "timestamp": row["current_time"],
                "current_time": row["current_time"],
                "vocs": int(float(row["vocs"])),
            }
        )
    return parsed_readings