import board
import simpleio
import time

#while True:
default_tune= [262, 294, 330, 349, 392, 440, 494, 523]



def play_tone( frequency = 440,gpio_pin = board.D18, duration=0.5):
    simpleio.tone(gpio_pin, frequency, duration)
    return 

def play_tune(tune_notes=default_tune):
    for t in tune_notes:
        play_tone(frequency=t)
        time.sleep(1)
    return
def buzzer(frequency = 440, gpio_pin = board.D18, duration = 0.5):
    play_tone(frequency, gpio_pin, duration)
    return

# Note Frequencies
# 262 hz, C4
# 294 hz, D4
# 330 hz, E4
# 349 hz, F4
# 392 hz, G4
# 440 hz, A4
# 494 hz B4
