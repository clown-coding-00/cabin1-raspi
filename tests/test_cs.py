import adafruit_max31855
from digitalio import DigitalInOut
import board
import time 
# Test SPI connections https://docs.circuitpython.org/en/latest/shared-bindings/busio/index.html#busio.SPI

def test_cs_connection():
    spi = board.SPI()
    cs = DigitalInOut(board.D21)
    print(f"Board is {board.board_id}")
    print(f"cs value {cs.value}")
    print(f"CS pin {cs._pin}")
    print(f"CS direction {cs.direction}")

test_cs_connection()
