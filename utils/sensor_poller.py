from __future__ import annotations

import copy
import threading
import time
from datetime import datetime
from typing import Any, Callable

from .sensor_logs import sensor_logs


class sensor_poller:
    """Polls sensors on a monotonic cadence, maintains dashboard state, and feeds sensor_logs."""

    def __init__(
        self,
        get_cabin_data: Callable[[], dict[str, Any]],
        logger: sensor_logs,
        poll_interval_seconds: float = 60.0,
        stop_event: threading.Event | None = None,
    ) -> None:
        self.get_cabin_data = get_cabin_data
        self.logger = logger
        self.poll_interval_seconds = poll_interval_seconds
        self.stop_event = stop_event if stop_event is not None else logger.stop_event

        # Shared state guarded by state_lock for Flask route reads
        self.state_lock = threading.Lock()
        self.last_updated = Any
        self.latest_sensor_readings: dict[str, Any] = {}
        self.previous_five_readings: list[dict[str, Any]] = []
        self.stats: dict[str, dict[str, Any]] = {
            "Stove": {"current": None, "min": None, "max": None},
            "Basement": {"current": None, "min": None, "max": None},
            "Cabin": {"current": None, "min": None, "max": None},
        }
        self.error_str: str | None = None

        self._thread: threading.Thread | None = None
        self._started = False

    @staticmethod
    def _update_min_max(bucket: dict[str, Any], value: Any) -> None:
        if value is None:
            return
        try:
            num = float(value)
        except (TypeError, ValueError):
            return
        bucket["current"] = num
        if bucket["min"] is None or num < bucket["min"]:
            bucket["min"] = num
        if bucket["max"] is None or num > bucket["max"]:
            bucket["max"] = num

    def _run_polling_loop(self) -> None:
        """Poll get_sensor_data() on a monotonic cadence without blocking Flask requests."""
        next_poll = time.monotonic()
        print(f"Poller error: {self.error_str}")
        while True:
            remaining = next_poll - time.monotonic()
            if remaining > 0:
                if self.stop_event.wait(timeout=remaining):
                    break

            try:
                
                cabin_data = self.get_cabin_data()
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                # reading.setdefault("timestamp", now_str)
                
                cabin1= cabin_data
                reading = cabin1["current_reading"]
                reading.setdefault("timestamp", now_str)
                reading.setdefault("current_time", reading["timestamp"])
                csv_row = {
                    "current_time": reading["timestamp"],
                    "Stove": reading.get("Stove", ""),
                    "Cabin": reading.get("Cabin", ""),
                    "Basement": reading.get("Basement", ""),
                    "Pressure": reading.get("Pressure", ""),
                    "Humidity": reading.get("Humidity", ""),
                    "vocs": reading.get("vocs", ""),
                }

                # 1. Append to the hourly CSV buffer under the logger's own lock
                self.logger.append_row(csv_row)
                print(f"CSV Row {csv_row}")
                # 2. Update cached dashboard state under state_lock (never hold both at once)
                with self.state_lock:
                    self.latest_sensor_readings.clear()
                    self.latest_sensor_readings.update(reading)

                    self.previous_five_readings.insert(0, copy.deepcopy(reading))
                    del self.previous_five_readings[5:]

                    self._update_min_max(self.stats["Stove"], reading.get("Stove"))
                    self._update_min_max(self.stats["Basement"], reading.get("Basement"))
                    self._update_min_max(self.stats["Cabin"], reading.get("Cabin"))

                    self.error_str = None

            except Exception as exc:
                with self.state_lock:
                    self.error_str = str(exc)

            now_mono = time.monotonic()
            next_poll += self.poll_interval_seconds
            if next_poll <= now_mono:
                next_poll = now_mono + self.poll_interval_seconds

    def start(self) -> threading.Thread | None:
        """Start the background sensor polling thread (idempotent)."""
        if self._started:
            return self._thread
        self._thread = threading.Thread(
            target=self._run_polling_loop,
            name="sensor-poller",
            daemon=True,
        )
        self._thread.start()
        self._started = True
        return self._thread

    def stop(self) -> None:
        """Signal the polling loop to stop."""
        self.stop_event.set()

    def get_dashboard_snapshot(self) : #-> tuple[dict[str, Any], dict[str, dict[str, Any]], list[dict[str, Any]]]:
        """Return thread-safe deep copies of latest reading, stats, and recent history."""
        with self.state_lock:
            return (
               # copy.deepcopy(self.self.last_updated),
                copy.deepcopy(self.latest_sensor_readings),
                copy.deepcopy(self.stats),
                copy.deepcopy(self.previous_five_readings),
            )
