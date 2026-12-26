import board
import busio

# Initialize hardware SPI (or use busio.SPI(board.SCK, board.MOSI, board.MISO))
spi = board.SPI()

# Wait until the SPI bus is locked
while not spi.try_lock():
    pass

try:
    spi.configure(baudrate=5000000, phase=0, polarity=0)
    
    # Prepare data to send and a buffer to receive
    write_buf = bytearray([0x01, 0x02, 0x03, 0x04])
    read_buf = bytearray(len(write_buf))
    
    # Simultaneously write and read back over the jumper wire
    spi.write_readinto(write_buf, read_buf)
    
    print("Sent:    ", [hex(b) for b in write_buf])
    print("Received:", [hex(b) for b in read_buf])
    
    if write_buf == read_buf:
        print("SUCCESS: SPI loopback passed!")
    else:
        print("FAILED: Data mismatch.")
finally:
    spi.unlock()

