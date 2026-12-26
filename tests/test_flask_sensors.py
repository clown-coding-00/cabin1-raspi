import time
from my_bme680_sensor import get_sensor_data
from my_max31855_sensor import get_sensor_temp_f
import board
from digitalio import DigitalInOut
spi = board.SPI()
i2c_address = 0x76
i2c = board.I2C()
    

def getSensorData( spi, i2c, i2c_address, debug=False):
    # If mode is true then use mock vlaues
    global stats
    current_time = time.strftime("%H:%M:%S")
    cs_d5 = DigitalInOut(board.D5)
    cs_d6 = DigitalInOut(board.D6)
    if debug is True:
        temp1, temp2, temp3, pressure, humidity, vocs = 1,1,1,1,1,1
    else:
    ## Set up sensor objects
        #max31855 deinits spi pins and bme680 deinits i2c pins
        temp1 = get_sensor_temp_f(board.D5, spi, cs_d5) # set board pin #5 for temp1
        temp2 = get_sensor_temp_f(board.D6, spi, cs_d6)# Set boardpin #6 for temp2
        temp3, pressure, humidity, vocs= get_sensor_data(i2c, i2c_address)
#        stats = update_temp_stats(temp1, temp2, temp3)
    latest_sensor_readings = {
    "Stove": temp1,
    "Cabin": temp2,
    "Basement": temp3,
    "Pressure": pressure, 
    "Humidity": humidity, 
    "vocs": vocs,
    "timestamp": current_time}
    return latest_sensor_readings
# updates min and max
def update_temp_stats(temp1: float,temp2: float,temp3: float):
    global stats

    readings = {
      "temp1": temp1,
      "temp2": temp2,
      "temp3": temp3}
    ## Update stats values
    stats["temp1"]["current"] =  temp1
    stats["temp2"]["current"] =  temp2
    stats["temp3"]["current"] =  temp3


    for name, value in readings.items():
        if name not in stats:
            stats[name] = {"min": value, "max": value}
        else:
            if value < stats[name]["min"]:
                stats[name]["min"] = value
            if value > stats[name]["max"]:
                stats[name]["max"] = value
    return stats


def load_i2c():
    return 


def load_spi():
    return 

def updateVirtualSensorFile():
    return 


print(getSensorData(spi, i2c, i2c_address))
