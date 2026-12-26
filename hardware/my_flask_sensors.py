import time
from .my_max31855_sensor import my_MAX31855_sensor
from .my_bme680_sensor import my_BME680_sensor
from .my_buzzer import play_tone, play_tune
import board
import copy
import threading
import time
from datetime import datetime
from typing import Any, Callable
from digitalio import DigitalInOut
import math

class cabin1_sensors:
    def __init__(self, spi, _pin1, _pin2, i2c, _i2c_address):
        self.spi = spi
        self.i2c = i2c
        self.i2c_address = _i2c_address
        self.pin1 = DigitalInOut(_pin1)
        self.pin2 = DigitalInOut(_pin2)
        self.previous_five_reading = []
        self.sensor_history= []
        self.current_reading = {}
        self.last_updated = time.strftime("%H:%M:%S")
        self.stats  = {
    "Stove": {"min": math.inf, "max": -math.inf, "current": -math.inf},
    "Cabin": {"min": math.inf, "max": -math.inf, "current": -math.inf},
    "Basement": {"min": math.inf, "max": -math.inf, "current": -math.inf},}
        self.set_BME680()
        self.set_MAX31855()

    def set_MAX31855(self):
        try:
            self.max_sensor_1= my_MAX31855_sensor(spi=self.spi, cs = self.pin1)
            self.max_sensor_2 = my_MAX31855_sensor(spi=self.spi, cs = self.pin2)
        except Exception as e:
            tb = e.__traceback__
            raise Exception.with_traceback(tb)

    def set_BME680(self):

        try:
            self.bme_sensor = my_BME680_sensor(i2c_address= self.i2c_address,i2c=self.i2c, debug= False)     
        except Exception as e:
            tb = e.__traceback__
            raise Exception.with_traceback(tb)

    def updateCabinData(self, debug=False):
        self.last_updated = time.strftime("%H:%M:%S")
        if debug: ## debug mode
            print(f"Debug mode : {debug}")
            self.current_reading = -1,-1, -1, 0,0,0
            return  {"Stove":-1,"Cabin":-1,"Basement":-1,"Pressure":0,"vocs":0,"Humidity":0}
        else:
        ## Set up sensor objects
            temp1 = self.max_sensor_1.get_sensor_temp_f()
            temp2 = self.max_sensor_2.get_sensor_temp_f()
            bme_data= self.bme_sensor.get_sensor_data()
            self.current_reading = {"Stove": temp1,"Basement": temp2,"Cabin": bme_data["degF"],"Pressure": bme_data["hPa"], "Humidity": bme_data["rH"], "vocs": bme_data["ohmns"],"timestamp": self.last_updated, "current_time": self.last_updated}
            self.sensor_history.insert(0, self.current_reading)
            self.previous_five_reading.insert(0, self.current_reading)
        self.updateSensorStats()
        if(len(self.previous_five_reading)>5): self.previous_five_reading.pop()
        if len(self.sensor_history) > 180: self.sensor_history.pop()
        return  {"stats": self.stats, "prev_readings": self.previous_five_reading, "current_reading": self.current_reading, "last_updated": self.last_updated, "sensor_history": self.sensor_history, "stove_temp": temp1}
  
    def updateSensorStats(self):
        self.stats["Stove"] = self.max_sensor_1.stats
        self.stats["Cabin"] = self.max_sensor_2.stats
        self.stats["Basement"] = self.bme_sensor.dashboard_stats

    def updateHistoryStats(self):
        #stats of last 100 readings
        pass
