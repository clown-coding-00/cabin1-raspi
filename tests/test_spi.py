import adafruit_max31855
from digitalio import DigitalInOut
import board
import time 
# Test SPI connections https://docs.circuitpython.org/en/latest/shared-bindings/busio/index.html#busio.SPI

def test_SPI_connection():
    spi = board.SPI()
    print(f"SPI pins {spi._pins}")
    print(f"SPI MISO {spi._spi.miso_pin}")

test_SPI_connection()
