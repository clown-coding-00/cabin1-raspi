import datetime
def _parse_time(value):
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None

def calculate_hourly_stats(historical_data):
    """
    Calculate summary stats from up to 180 minute-by-minute readings.

    Expected item format:
    {"current_time": ..., "Stove": ..., "Cabin": ..., "Basement": ...,
     "Pressure": ..., "Humidity": ..., "vocs": ...}
    """
    if not historical_data or len(historical_data) < 3:
        return {
            "start_time": None,
            "end_time": None,
            "avg_stove_reading": None,
            "pressure_difference": None,
            "stove_temp_difference": None,
        }

    # Ensure chronological order if current_time is a datetime or ISO string
    # parsed = [(i, _parse_time(row.get("current_time")), row) for i, row in enumerate(historical_data)]
    # if all(ts is not None for _, ts, _ in parsed):
    #     parsed.sort(key=lambda item: item[1])
    #     ordered = [row for _, _, row in parsed]
    #     first_ts, last_ts = parsed[0][1], parsed[-1][1]
    #     elapsed_minutes = (last_ts - first_ts).total_seconds() / 60.0
    # else:
    #     ordered = historical_data
    elapsed_minutes = float(len(historical_data) - 1)

    start_time = historical_data[0].get("current_time")
    end_time = historical_data[-1].get("current_time")

    # 3-hour average stove temperature
    stove_vals = [
        float(r["Stove"])
        for r in historical_data
        if isinstance(r.get("Stove"), (int, float))
    ]
    avg_stove_reading = sum(stove_vals) / len(stove_vals) if stove_vals else None

    # 3-hour pressure difference (latest - earliest)
    pressure_vals = [
        float(r["Pressure"])
        for r in historical_data
        if isinstance(r.get("Pressure"), (int, float))
    ]
    pressure_difference = (
        pressure_vals[-1] - pressure_vals[0]
        if len(pressure_vals) >= 2
        else None
    )

    # Stove temperature rate of change per 15 minutes (+ warming, - cooling)
    if len(stove_vals) >= 2 and elapsed_minutes > 0:
        stove_temp_difference = ((stove_vals[-1] - stove_vals[0]) / elapsed_minutes) * 15.0
    else:
        stove_temp_difference = None

    return {
        "start_time": start_time,
        "end_time": end_time,
        "avg_stove_reading": round(avg_stove_reading, 1) if avg_stove_reading is not None else None,
        "pressure_difference": round(pressure_difference, 2) if pressure_difference is not None else None,
        "stove_temp_difference": round(stove_temp_difference, 1) if stove_temp_difference is not None else None,
    }