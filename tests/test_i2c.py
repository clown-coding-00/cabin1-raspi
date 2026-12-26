import threading
import time as timer
from os import path
from busio import I2C, SPI
from adafruit_blinka.microcontroller.generic_linux.i2c import I2C as _I2C
from adafruit_blinka.microcontroller.generic_linux.spi import SPI as _SPI
from adafruit_extended_bus import ExtendedI2C as I2C

class ExtendedI2C(I2C):
    """Extended I2C is a busio extension that allows creating a compatible
    I2C object using the Bus ID number. The bus ID is the number at the end
    of /dev/i2c-# and you can find which I2C devices you have by typing
    ``ls /dev/i2c*``"""

    # pylint: disable=super-init-not-called
    def __init__(self, bus_id):
        self.init(bus_id)

    # pylint: enable=super-init-not-called

    # pylint: disable=arguments-differ
    def init(self, bus_id):
        self.deinit()

        # Check if the file /dev/i2c-{bus_id} exists and error if not
        if not path.exists(f"/dev/i2c-{bus_id}"):
            print(f"path exists for /dev/i2c-{bus_id}")
            raise ValueError(f"No device found for /dev/i2c-{bus_id}")
        # Attempt to open using _I2C
        self._i2c = _I2C(bus_id, mode=_I2C.MASTER)

        self._lock = threading.RLock()

    # pylint: enable=arguments-differ
count = 0
i2c = I2C(1)
while count<10:
# Create library object using our Extended Bus I2C port
	#i2c = I2C(1)  # Device is /dev/i2c-1
	print(i2c)
	timer.sleep(5)
	count = count + 1
