from flask import Flask, render_template
# https://srdata.nist.gov/its90/download/type_k.tab
import logging
import math
from .utils.my_buzzer import play_tone
from .utils.cabin1_stats import calculate_hourly_stats
from .hardware import my_flask_sensors
import time
from datetime import datetime
from typing import Any, Callable
from .hardware.my_flask_sensors import cabin1_sensors
from .utils.sensor_logs import COLUMNS, sensor_logs
from .utils.sensor_poller import sensor_poller
import os
import threading
import datetime
import time
import board
from digitalio import DigitalInOut

app = Flask(__name__,static_folder="static")
TIME_MONO  = time.monotonic()
COLUMNS = ["current_time", "Stove", "Cabin", "Basement", "Pressure", "Humidity", "vocs"]
NEXT_RUN = time.monotonic()
BASE_DIR = "/home/cabin1/Desktop/cabin1/"
LOG_DIR = os.path.join(BASE_DIR, "logs/")

## Global Vars
## Ensure board gpio pins are correctly configured
SPI = board.SPI()
PIN_SENSOR1 = board.D20
PIN_SENSOR2 = board.D21
I2C_ADDRESS = 0x76
I2C = board.I2C()
PWM_PIN = board.D18
BUZZER_SOUNDED =  False
sensorSetUp = None
dashboard_data: list[dict] = [{}]
hourly_readings: list[dict]  = [{}] ## Hourly log of data
current_reading = {}


temp_log = []
custom_font = False
log_columns = ["current_time", "Stove", "Cabin", "Basement", "Pressure", "Humidity", "vocs"]
prev_temp = [math.inf, math.inf]

stats = {
    "Stove": {"min": math.inf, "max": -math.inf, "current": -math.inf},
    "Cabin": {"min": math.inf, "max": -math.inf, "current": -math.inf},
    "Basement": {"min": math.inf, "max": -math.inf, "current": -math.inf},
}
@app.route("/buzzer")
def test_buzzer():
    play_tone()
    buzzer_sounded = True # Test busser
    return "Buzzer sounded"

@app.route("/")
def hello_world():
    global stats
    return render_template(
                "stats.html", 
                stats=stats,
                inf=float("inf"),
            )


@app.route("/now")
def get_readings_now():
    global stats, prev_temp   
    sensor_data = safe_get_sensor_data()
    current_reading = sensor_data.get("current_reading", {})
    output_str = " "
    if sensor_data != None:
        for k, v in current_reading.items():
            output_str = output_str + f"{k}     {v}\n "
        return output_str
    return f"{output_str} \n {e}"

@app.route("/history")
def get_history_now():
    global stats, prev_temp   
    sensor_data= safe_get_sensor_data()
    sensor_history = sensor_data.get("sensor_history", [{}])
    output_str = f"historical stats of the previous {len(sensor_history)} readings\n"
    hourly_stats = update_hourly_stats(sensor_history)
    for k, v in hourly_stats.items():
        output_str = output_str + f"{k}     {v}\n "
    return f"{output_str} \n {e}"


@app.route("/stats")
def flask_stats():
    global stats, prev_temp
    today= datetime.datetime.today()
    date = f"{today}"
    latest_sensor_readings, stats, _ = {"current_time": "00"}, {}, []
    current_time = latest_sensor_readings.get("current_time", time.strftime("%H:%M:%S"))
    try:
        latest_sensor_readings, stats, _ = poller.get_dashboard_snapshot()
        return render_template(
            "stats.html",
            latest_sensor_readings = latest_sensor_readings,
            last_updated =current_time,
            stats=stats,
            inf=float("inf"))
    except Exception as e:
        return render_template(
        "error.html",
        error_str = e, 
        last_updated = current_time)


@app.route("/metrics")
def getMetrics():
    latest_sensor_readings, stats, previous_five_readings, cabin_stats = {"current_time": "--"}, {}, [], {}
    try: 
        latest_sensor_readings, stats, previous_five_readings = poller.get_dashboard_snapshot()
        cabin_stats = stats
    except Exception as e:
        raise e
    data = {"Latest-Sensor-Readings": latest_sensor_readings, "Stats": cabin_stats, "Previous-Five-Readings": previous_five_readings}
    return data

@app.route("/three_hour_data")
def getThreeHourOverview():
    latest_sensor_readings, stats, previous_five_readings, cabin_stats = {"current_time": "--"}, {}, [], {}
    sensor_history  = []
    error_str = ""
    sensor_data = safe_get_sensor_data()
    current_reading =sensor_data.get("current_reading", {})
    stove_temp = current_reading.get("Stove", 250)
    status_level = setDashColor(stove_temp)
    try: 
        sensor_history = sensor_data.get("sensor_history", [{}])
        current_reading  = sensor_data.get("current_reading", {})
        current_reading.get("last_updated", "-")
    except Exception as e:
        error_str = e

    return render_template("three_hour_data.html", hourly_data=sensor_history, status_level=status_level, error_str = error_str)

    
@app.route("/dashboard_data")
def get_dashboard_data():
    output= gatherDashboardData()
    print(f"Update dashboard data at {datetime.datetime.now()}")
    print(f"Update with level {output['status_level']}")
    sensor_data= safe_get_sensor_data()
    current_reading  = sensor_data.get("current_reading", {})
    last_updated = current_reading.get("current_time", "-")
    if output["error_str"] == "":
        return render_template(
        "sensor_dashboard.html",
        status_level = output["status_level"],
        buzzer_sounded=BUZZER_SOUNDED,  # bool: shows the red alert banner when True
        last_updated=last_updated,  # str: "" shows "No reading yet"
        latest_sensor_readings=output["latest_sensor_readings"],
        reading_stats=output["reading_stats"],
        stats = output["stats"],
        hourly_data = output["previous_five_readings"],
        previous_five_readings=output["previous_five_readings"],
        hourly_stats=output["hourly_stats"],
        error_str = output["error_str"])
    else: 
        return render_template("error.html",error_str = f"{output["error_str"]} ", last_updated =output["current_time"])
    

def gatherDashboardData():
    current_time, hourly_stats = "", {}
    latest_sensor_readings, stats, previous_five_readings, reading_stats = {"current_time": "--"}, {}, [], {}
    sensor_data = safe_get_sensor_data()
    sensor_history = sensor_data.get("sensor_history", [{}])
    latest_sensor_readings = sensor_data.get("latest_sensor_readings", {})
    stove_temp= sensor_data.get("stove_temp", -1)
    previous_five_readings = sensor_data.get("prev_readings", [])
    last_updated = sensor_data.get("last_updated", "-")
    stats = sensor_data.get("stats", {})
    current_reading = sensor_data.get("current_reading", {})
    stove_temp = current_reading.get("Stove", 0)
    output = {"latest_sensor_readings": latest_sensor_readings, 
              "previous_five_readings": previous_five_readings,
              "current_reading": current_reading,
              "stove_temp": -1,"status_level": -1, 
              "last_updated": last_updated,
              "current_time": last_updated, "reading_stats": reading_stats, "stats": stats,
              "hourly_stats": hourly_stats, "error_str": ""}
    try:
        current_time = latest_sensor_readings.get("current_time", "--")
        output["latest_sensor_readings"], output["stats"], output["previous_five_readings"] = poller.get_dashboard_snapshot()
        output["stove_temp"] =stove_temp,
        output["status_level"] = setDashColor(stove_temp)
        output["current_time"] = current_time
        output["stats"] = stats
        output["last_updated"] = current_time
        output["reading_stats"] = stats
        output["hourly_stats"] = update_hourly_stats(sensor_history)
      
#return latest_sensor_readings, stove_temp, status_level, current_time, reading_stats, hourly_stats, error_str
    except Exception as e:
        output['error_str'] = f"{output["error_str"]} \n {e}"
    return output

def update_temp_stats(temp1: float,temp2: float,temp3: float):
    global stats, prev_temp
    readings = {"Cabin": temp1,"Stove": temp2, "Basement": temp3}
    #prev_temp.insert(temp1)
    ## Update stats values
    for key,value in readings.items():stats[key]["current"]= value
    stats["Cabin"]["current"] =  temp1
    stats["Stove"]["current"] =  temp2
    stats["Basement"]["current"] =  temp3
    for name, value in readings.items():
        if name not in stats:
            stats[name] = {"min": value, "max": value}
        else:
            if value < stats[name]["min"]:
                stats[name]["min"] = value
            if value > stats[name]["max"]:
                stats[name]["max"] = value
def update_hourly_stats(hourly_readings) -> dict[str, float]:
    """Compute average Stove, Pressure span (max - min), and Stove span (max - min)."""
    if not hourly_readings:
        raise ValueError("readings must not be empty")
    results = calculate_hourly_stats(hourly_readings)
    return results

      
def manageStove(t1 , t2, min,max,buzzer_disabled=False ):
    ## Check stove temp from previous reading and set buzzer
    global BUZZER_SOUNDED
    buzzer = False
    ## t1 is older reading, t2 is newer reading, min/max are the qualifying range
    if buzzer_disabled : # t2<1
        BUZZER_SOUNDED = False
        return 
    elif ( t1>=min and t1<= max): # Temp is decreasing and is in qualifying range
        play_tone(frequency = 440,gpio_pin = PWM_PIN, duration=0.5)
        buzzer = True
        BUZZER_SOUNDED = True
        print(f"Buzzer sounded at stove temp {t2}")
    else: BUZZER_SOUNDED = False
    return buzzer


# logger.start()
# logger.register_shutdown_hooks()
# poller.start()




def setDashColor(temp):
    s = int(temp)
    if s < 150:       # covers s < 0, s < 160, and the 160 <= s < 180 gap
        return 6
    elif s < 200:     # 180 <= s < 200
        return 5
    elif s < 250:     # 200 <= s < 220
        return 4
    elif s < 300:     # 220 <= s < 250
        return 3
    elif s < 330:     # 250 <= s < 300
        return 2
    else:             # 300 <= s
        return 1

def safe_get_sensor_data():
    global hardware_lock
    with hardware_lock:
        return cabin1.updateCabinData()


logger = sensor_logs(log_dir=LOG_DIR,columns=COLUMNS,interval_seconds=3600.0)   
def setCabin( logger):
    global hardware_lock
    sensor_history : dict[str, Any] = {"historical_data": [],}
    result = logger.load_recent_sensor_history(sensor_history)
    try: 
        with hardware_lock:
            cabin = my_flask_sensors.cabin1_sensors(spi=  SPI, _pin1=PIN_SENSOR1, _pin2=PIN_SENSOR2, i2c=I2C,_i2c_address= I2C_ADDRESS  )
            cabin.sensor_history = result
            cabin.previous_five_reading = result[0:5]
            return cabin, None
    except Exception as e: 
        return None, e

global hardware_lock
#cabin1 = my_flask_sensors.cabin1_sensors(spi=  SPI, _pin1=PIN_D5, _pin2=PIN_D6, i2c=I2C,_i2c_address= I2C_ADDRESS  )
hardware_lock = threading.Lock()



# setCabin SPI, PIN_D5, PIN_D6, I2C_ADDRESS, I2C, PWM_PIN, 
cabin1, sensorSetUp = setCabin(logger)

poller = sensor_poller(
    get_cabin_data=safe_get_sensor_data,
    logger=logger,
    poll_interval_seconds=60.0,
)


logger.start()
logger.register_shutdown_hooks()
poller.start()

    
if __name__ == "__main__":
    app = Flask(__name__,static_folder="static")
    app.run()






