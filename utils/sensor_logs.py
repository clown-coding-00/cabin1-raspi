from __future__ import annotations

import atexit
import csv
import os
import signal
import sys
import threading
import time
from datetime import datetime
from typing import Any
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any


COLUMNS = [
    "current_time",
    "Stove",
    "Cabin",
    "Basement",
    "Pressure",
    "Humidity",
    "vocs",
]

LOG_INTERVAL_SECONDS = 3600.0  # 1 hour


class sensor_logs:
    """Buffers sensor readings and flushes them hourly (and on shutdown) to daily CSV files."""

    def __init__(
        self,
        log_dir: str = ".",
        columns: list[str] | None = None,
        interval_seconds: float = LOG_INTERVAL_SECONDS,
    ) -> None:
        self.log_dir = log_dir
        self.columns = list(columns) if columns is not None else list(COLUMNS)
        self.interval_seconds = interval_seconds

        self.data_log: list[dict[str, Any]] = []
        self.data_log_lock = threading.Lock()
        self.stop_event = threading.Event()

        self._thread: threading.Thread | None = None
        self._started = False
        self._shutdown_lock = threading.Lock()
        self._shutdown_done = False

    def _daily_csv_path(self, now: datetime | None = None) -> str:
        """Return sensor-data-day-month-year.csv for the given date."""
        current = now or datetime.now()
        filename = f"sensor-data-{current.day}-{current.month}-{current.year}.csv"
        return os.path.join(self.log_dir, filename)

    def append_row(self, row: dict[str, Any]) -> None:
        """Thread-safely append a single sensor row to the in-memory CSV buffer."""
        with self.data_log_lock:
            self.data_log.append(row)

    def flush_to_csv(self, clear_after_flush: bool = True) -> int:
        """Drain buffered rows from data_log and append them to today's CSV."""
        with self.data_log_lock:
            if not self.data_log:
                return 0
            rows_to_write = list(self.data_log)
            if clear_after_flush:
                self.data_log.clear()

        csv_path = self._daily_csv_path()
        os.makedirs(self.log_dir, exist_ok=True)
        file_exists = os.path.isfile(csv_path) and os.path.getsize(csv_path) > 0
        print(f"log dir is {self.log_dir}")
        with open(csv_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.columns, extrasaction="ignore")
            if not file_exists:
                writer.writeheader()
            for entry in rows_to_write:
                writer.writerow({col: entry.get(col, "") for col in self.columns})
        print(f"Wrote to csv {csv_path} with {len(rows_to_write)}")
        return len(rows_to_write)

    def _run_hourly_loop(self) -> None:
        """Perpetually flush data_log to daily CSV files using time.monotonic."""
        next_flush = time.monotonic() + self.interval_seconds

        while True:
            remaining = next_flush - time.monotonic()
            if remaining > 0:
                if self.stop_event.wait(timeout=remaining):
                    break

            try:
                self.flush_to_csv(clear_after_flush=True)
            except Exception as exc:
                # Keep the perpetual loop alive on transient disk/permission errors.
                print(f"[csv-logger] Failed to flush data_log: {exc}")

            # Advance on the monotonic schedule; resync if a long stall skipped past it.
            now_mono = time.monotonic()
            next_flush += self.interval_seconds
            if next_flush <= now_mono:
                next_flush = now_mono + self.interval_seconds

    def start(self) -> threading.Thread | None:
        """Start the background hourly CSV logger thread (idempotent)."""
        if self._started:
            return self._thread
        self.stop_event.clear()
        self._thread = threading.Thread(
            target=self._run_hourly_loop,
            name="hourly-csv-logger",
            daemon=True,
        )
        self._thread.start()
        self._started = True
        print(
            f"logger start?: {self._started} with log dir {self.log_dir} and {len(self.data_log)}"
        )
        return self._thread

    def stop(self) -> None:
        """Signal the background logger thread to stop."""
        self.stop_event.set()

    def flush_on_shutdown(self, signum: int | None = None, frame: Any = None) -> None:
        """Stop the background logger and flush buffered data_log rows once."""
        with self._shutdown_lock:
            if self._shutdown_done:
                return
            self._shutdown_done = True

        self.stop_event.set()
        try:
            written = self.flush_to_csv(clear_after_flush=True)
            print(f"[csv-logger] Flushed {written} rows on shutdown.")
        except Exception as exc:
            print(f"[csv-logger] Shutdown flush failed: {exc}")

        # Preserve default exit behavior after a signal so systemd/gunicorn can finish stopping.
        if signum == signal.SIGINT:
            raise KeyboardInterrupt
        if signum == signal.SIGTERM:
            sys.exit(0)

    def register_shutdown_hooks(self) -> None:
        """Register atexit and SIGINT/SIGTERM hooks to flush remaining rows."""
        atexit.register(self.flush_on_shutdown)
        signal.signal(signal.SIGTERM, self.flush_on_shutdown)
        signal.signal(signal.SIGINT, self.flush_on_shutdown)
        
    def load_recent_sensor_history(self,cabin1_sensors, max_len = 100):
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