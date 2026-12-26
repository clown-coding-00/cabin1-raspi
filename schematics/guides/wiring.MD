## Wiring configuration 
Update the below variables to the correct GPIO pin
```
PIN_SENSOR1 = board.D20
PIN_SENSOR2 = board.D21
```
##  Current Wiring Configuration
| Sensor Wiring | Function | BCM | Pin | Pin | BCM | Function | Sensor Wiring |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| BME VIN pin, purple cable| **3.3V Power** | - | **1** | **2** | - | **5V Power** | |
|BME SDA, grey | I2C1 SDA | GPIO2 | **3** | **4** | - | **5V Power** | |
| BME SCL, white| I2C1 SCL | GPIO3 | **5** | **6** | - | **GND** | |
| | GPCLK0 | GPIO4 | **7** | **8** | GPIO14 | UART TXD | |
| BME ground, black| **GND** | - | **9** | **10** | GPIO15 | UART RXD | |
| | General Purpose | GPIO17 | **11** | **12** | GPIO18 | PCM CLK / PWM0 | |
| | General Purpose | GPIO27 | **13** | **14** | - | **GND** | |
| | General Purpose | GPIO22 | **15** | **16** | GPIO23 | General Purpose | |
| Red joined output cable for MAX sensors SPI| **3.3V Power** | - | **17** | **18** | GPIO24 | General Purpose | |
| | SPI0 MOSI | GPIO10 | **19** | **20** | - | **GND** | |
| Yellow output cable for Max Sensor SPI| SPI0 MISO | GPIO9 | **21** | **22** | GPIO25 | General Purpose | |
| Blue output cable for MAX sensor CLK| SPI0 SCLK | GPIO11 | **23** | **24** | GPIO8 | SPI0 CE0 | |
| | **GND** | - | **25** | **26** | GPIO7 | SPI0 CE1 | |
| | ID EEPROM (ID_SD) | GPIO0 | **27** | **28** | GPIO1 | ID EEPROM (ID_SC) | |
| | General Purpose | GPIO5 | **29** | **30** | - | **GND** | |
| | General Purpose | GPIO6 | **31** | **32** | GPIO12 | PWM0 | |
| | PWM1 | GPIO13 | **33** | **34** | - | **GND** |Black, ground for MAX cables |
| | PCM FS / PWM1 | GPIO19 | **35** | **36** | GPIO16 | General Purpose | |
| | General Purpose | GPIO26 | **37** | **38** | GPIO20 | PCM DIN | CS input for MAX sensor 2|
| | **GND** | - | **39** | **40** | GPIO21 | PCM DOUT | CS input  for MAX sensor 1|