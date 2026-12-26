import adafruit_max31855
from digitalio import DigitalInOut
import board
import time 
### Library https://github.com/adafruit/adafruit-max31855-library
## Circuitpython https://github.com/adafruit/Adafruit_CircuitPython_MAX31855



def max3155_sensor_test(pin_num, sensor_name):
    spi = board.SPI()
    print(spi)
    cs = DigitalInOut(pin_num)
    count = 0
    print(cs)
    max31855 = adafruit_max31855.MAX31855(spi, cs)
    print(max31855)
#    print(dir(max31855))
    print(f"Sensor {sensor_name} NIST temp : {max31855.temperature_NIST}")
    print(f"SPI {sensor_name} Device info:  {max31855.spi_device}")
    print(f"Sensor {sensor_name} Reference Temp:  {max31855.reference_temperature}")
    # while count < 500:
    tempC = max31855.temperature
    tempF = tempC * 9 / 5 + 32
    print(f"Temperature: {tempC} C {tempF} F ")
    print(f"Sensor Data : {max31855.data}")
    time.sleep(2.0)
    spi.deinit()
    return tempC




def max3155_sensor_double_test():
    count = 0
    while count < 500:
        max3155_sensor_test(board.D5, "Sensor 1")
        max3155_sensor_test(board.D6, "Sensor 2")
       # print(f"Sensor Data 2: {max31855_two.data}")
        time.sleep(2.0)
        count = count +1
    return True

max3155_sensor_double_test()
