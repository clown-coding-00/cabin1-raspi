
import pwmio
import board
import time

buzzer = pwmio.PWMOut(board.D6, variable_frequency=True)

buzzer.frequency = 440 ## A4
OFF = 0
ON = 2**15 # 32768 value is 50% duty cycle, a square wave

buzzer.duty_cycle = ON
buzzer.duty_cycle = OFF

def play_tones(TONE_FREQ):
    # Play tones going from start to end of list.
    for i in range(len(TONE_FREQ)):
        buzzer.frequency = TONE_FREQ[i]
        time.sleep(0.5)  # Half second delay.
    # Then play tones going from end to start of list.
    for i in range(len(TONE_FREQ)-1, -1, -1):
        buzzer.frequency = TONE_FREQ[i]
        time.sleep(0.5)


# Note Frequencies
# 262 hz, C4
# 294 hz, D4
# 330 hz, E4
# 349 hz, F4
# 392 hz, G4
# 440 hz, A4
# 494 hz B4