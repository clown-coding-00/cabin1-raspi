import adafruit_max31855
from digitalio import DigitalInOut
import board
import time 
### Library https://github.com/adafruit/adafruit-max31855-library
## Circuitpython https://github.com/adafruit/Adafruit_CircuitPython_MAX31855


def max3155_sensor_test():
    spi = board.SPI()
    print(spi)
    cs = DigitalInOut(board.D20)
    count = 0
    print(cs)
    max31855 = adafruit_max31855.MAX31855(spi, cs)
    print(max31855)
#    print(dir(max31855))
    print(f"testing max31855")
    print(f"Sensor NIST temp : {max31855.temperature_NIST}")
    print(f"SPI Device info:  {max31855.spi_device}")
    print(f"Sensor Reference Temp:  {max31855.reference_temperature}")
    while count <2:
        tempC = max31855.temperature
        tempF = tempC * 9 / 5 + 32
        print(f"Temperature: {tempC} C {tempF} F ")
        print(f"Sensor Data : {max31855.data}")
        time.sleep(2.0)
        count = count +1
    return tempC

max3155_sensor_test()
