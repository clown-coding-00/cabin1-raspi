from gpiozero import LEDBoard
from gpiozero import LED
from time import sleep
from signal import pause

## Only works on raspi

import os
import re
def get_cpu_temp():
    t = os.popen('vcgencmd measure_temp').readline() # get cpu temp
    #digits = re.findall(r'\d+', t)
    #dec = digits
    digits= re.search(r'-?\d+(?:\.\d+)?', t)
    return float(digits[0])


#print(get_cpu_temp())
