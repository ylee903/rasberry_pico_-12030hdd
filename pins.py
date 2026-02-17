# pins.py
from machine import Pin, PWM

# Define pins ONCE
pinOnBoardLED = Pin("LED", Pin.OUT)
pin0 = Pin(0, Pin.OUT)
pin1 = Pin(1, Pin.IN, Pin.PULL_DOWN)
pin2 = Pin(2, Pin.IN, Pin.PULL_DOWN)
pin3 = Pin(3, Pin.IN, Pin.PULL_DOWN)
pin4 = Pin(4, Pin.IN, Pin.PULL_DOWN)
pin5 = Pin(5, Pin.IN, Pin.PULL_DOWN)
pin6 = Pin(6, Pin.OUT)
pin7 = Pin(7, Pin.OUT)
pin8 = Pin(8, Pin.OUT)
pin9 = Pin(9, Pin.OUT)
pin10 = Pin(10, Pin.OUT)
pin11 = Pin(11, Pin.OUT)
pin12 = Pin(12, Pin.OUT)
pin13 = Pin(13, Pin.OUT)
pin14 = Pin(14, Pin.OUT)
pin15 = Pin(15, Pin.OUT)
pin16 = Pin(16, Pin.IN, Pin.PULL_UP) # "Left" Button
pin17 = Pin(17, Pin.IN, Pin.PULL_UP) # "Up" Button
pin18 = Pin(18, Pin.IN, Pin.PULL_UP) # "Right" Button
pin19 = Pin(19, Pin.IN, Pin.PULL_UP) # "Bottom" Button
pin20 = Pin(20, Pin.IN, Pin.PULL_UP) # "Enter" Button
buzzer = PWM(Pin(21))
# pin21 = Pin(21, Pin.OUT) # This pin is used for the buzzer with PWM, so we won't define it as a regular digital output.
pin22 = Pin(22, Pin.OUT)
# These do not physically exist on the Pico.
# pin23 = Pin(23, Pin.IN, Pin.PULL_UP)
# pin24 = Pin(24, Pin.OUT)
# pin25 = Pin(25, Pin.OUT)
# pin26 = Pin(26, Pin.OUT) # currently used for display
# pin27 = Pin(27, Pin.IN, Pin.PULL_DOWN) # example: input with pull-down (reads 0 when not connected, 1 when powered) # currently used for display
pin28 = Pin(28, Pin.IN, Pin.PULL_UP) # example: input with pull-up (reads 1 when not connected, 0 when grounded)

# give extra names for our specific application
STATUS_LED = pinOnBoardLED
PB1 = pin1
PB2 = pin2
PB3 = pin3
PB4 = pin4
PB5 = pin5

PMP01 = pin10
VLV01 = pin11
VLV02 = pin12
