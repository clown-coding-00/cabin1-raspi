import adafruit_max31855
from digitalio import DigitalInOut
import board

def board_values():
#    board_values = dir(board)
    print(f"board is {board.board_id}")
  #  print(f"board pins")
 #   print(board.pin)
    print(f"i2c ports {board.pin.i2cPorts}")
    print(f"SPI ports {board.pin.spiPorts}")
    print(f"Board SCL & SDA pins {board.pin.SCL}  {board.pin.SDA}")

board_values()
