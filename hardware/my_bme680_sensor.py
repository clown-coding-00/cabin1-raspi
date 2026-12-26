import time
import board
import adafruit_bme680
import math
import datetime


class my_BME680_sensor:
    def __init__(self, i2c, i2c_address=0x76, debug = False):
        ts = datetime.datetime.now()
        self.i2c = i2c
        self.i2c_address = i2c_address # default is 0x76 but can be 0x77
        self.mode = debug
        self.sensor = adafruit_bme680.Adafruit_BME680_I2C(i2c, address=i2c_address, debug=debug) 
        self.sensor_stats = {} # dict for holding the sensor stats
        initial_stats = {"min": [math.inf,ts] ,"max": [-math.inf,ts]} # Set min/max dict
        s = self.sensor
        self.degF = self.getTemperature()
        self.initial_reading= {"rH": s.relative_humidity, "hPa": s.pressure, "ohmns":s.gas, "degF": self.getTemperature()}
        s.sea_level_pressure = 1022 # calibrate to see level pressure
        self.dashboard_stats = {"min": math.inf, "max": -math.inf, "current": self.getTemperature()}
        for key, value in self.initial_reading.items():
            i = initial_stats.copy()
            i["min"] = [value,ts]
            i["max"] = [value, ts]
            self.sensor_stats.update({key: i})
            #self.sensor_stats[key] = initial_stats.copy()
            #self.initial_reading[key] = value
        #return self.sensor       
        
    def get_sensor_data(self, unit = True):
        ts = datetime.datetime.now()
        s = self.sensor
        degF = self.getTemperature()
        readings ={"rH": s.relative_humidity, "hPa": s.pressure, "ohmns":s.gas, "degF": degF}
        self.update_sensor_values(ts, readings)
        self.update_stats_for_dash(degF=degF)
        return  readings

        return round(degF,2), round(s.pressure,2), round(s.relative_humidity,2), round(s.gas,1)
    
    def update_sensor_values(self,ts, sensor_readings):
        for key_unit, sensor_value in sensor_readings.items():
            try:
                self.update_stats_by_unit(ts, sensor_value, key_unit)
            except Exception as e:
                print(f"Exception cause: {e.__cause__} at {e}")
                continue
     
    def get_sensor_temp_f(self):
        degF = self.getTemperature()
        self.update_stats_for_dash(degF)
        return self.dashboard_stats["current"]

    
    def update_stats_by_unit(self, time, reading, unit_type):
        if float(reading) > self.sensor_stats[unit_type]["max"][0]: 
            self.max = [reading, time]
        if float(reading) < self.sensor_stats[unit_type]["min"][0]: 
            self.min = [reading, time]
        return 
    def update_stats_for_dash(self, degF):
        self.dashboard_stats = {
            "min": self.sensor_stats["degF"]["min"][0],
            "max": self.sensor_stats["degF"]["max"][0],
            "current": self.getTemperature()}
        return self.dashboard_stats
    def getTemperature(self):
        return self.sensor.temperature  * 9/5 + 32
# def get_sensor_data(i2c, i2c_address):
#     # Create sensor object, communicating over the board's default I2C bus
#     #i2c addresses either 0x77 or 0x76

#     bme680 = adafruit_bme680.Adafruit_BME680_I2C(i2c, address=i2c_address, debug=False) 
#     bme680.sea_level_pressure = 1022 ## Calibrate
#     t = bme680.temperature* 9 / 5 + 32
#     pressure = bme680.pressure
#     humidity = bme680.humidity
#     vocs = bme680.gas
#     return round(t, 2), round(pressure,2), round(humidity,2), vocs



# def get_sensor_temp(i2c, i2c_address):
#     bme680 = get_sensor(i2c, i2c_address)
#     t = bme680
#     i2c.deinit()
#     return t
