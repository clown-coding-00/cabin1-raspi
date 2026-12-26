import adafruit_max31855
from digitalio import DigitalInOut
import math
import board
import time 
### Library https://github.com/adafruit/adafruit-max31855-library
## Circuitpython https://github.com/adafruit/Adafruit_CircuitPython_MAX31855
class my_MAX31855_sensor:
    def __init__(self, spi, cs, unit = True):
        try:
            self.spi = spi
            self.cs = cs
            self.sensor = adafruit_max31855.MAX31855(self.spi, self.cs)
            self.temperature = -math.inf
            self.degF = self.getTemperature()
            self.min = math.inf
            #self.stats = {"min": math.inf, "max": -math.inf}
            self.stats = {"min": math.inf, "max": -math.inf, "current": self.degF}
        except Exception as e:
            return e

    def get_sensor_temp_f(self):
        self.degF = self.getTemperature()
        self.update_stats( self.degF)
        return round(self.degF,2)

    def update_stats(self, reading):
        if reading > self.stats["max"]: self.stats["max"] = reading
        if reading < self.stats["min"]: self.stats["min"] = reading
        return 
    def getTemperature(self):
        self.temperature = self.sensor.temperature * 9/5 + 32
        return self.temperature


# Rasie exception here