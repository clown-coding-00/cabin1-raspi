import board
import digitalio
from adafruit_bus_device.spi_device import SPIDevice

spi = board.SPI()
cs = digitalio.DigitalInOut(board.D20) # Change to your CS pin
device = SPIDevice(spi, cs, baudrate=1000000, polarity=0, phase=0)

with device as bus:
    # Write a register address and read 1 byte back
    bus.write(bytearray([0x80]))
    result = bytearray(1)
    bus.readinto(result)
    print(result)
    print("Device response:", hex(result[0]))
