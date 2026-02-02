import time
from utils.brick import EV3ColorSensor, EV3UltrasonicSensor, Motor, reset_brick, TouchSensor, EV3GyroSensor, wait_ready_sensors

TOUCH_SENSOR_1 = TouchSensor(1)
COLOR_SENSOR = EV3ColorSensor(2)
ULTRASONIC_SENSOR = EV3UltrasonicSensor(3)
GYRO_SENSOR = EV3GyroSensor(4)
LEFT_MOTOR = Motor('A')
RIGHT_MOTOR = Motor('B')

stop = False
door = False
straight = False
rotate_l = False
rotate_r = False

"""
sound1 = sound.Sound(duration=0.3, pitch="C4", volume=500)
sound2 = sound.Sound(duration=0.3, pitch="E4", volume=500)
sound3 = sound.Sound(duration=0.3, pitch="G4", volume=500)
sound4 = sound.Sound(duration=0.3, pitch="C5", volume=500)

sound_list = [sound1, sound2, sound3, sound4]

"""

GYRO_SENSOR.set_mode("abs")
while True:
    value = GYRO_SENSOR.get_abs_measure()
    print(value)
    
    if value is not None and value >= 90:
        
    
"""

def play_siren():
    try:
        while True:
            while not stop:
                while not door:
                    sound = sound_list[switch]
                    sound.play()
                    wait(1)
                    switch = (switch + 1) % 4
                    
    except BaseException:  # capture all exceptions including KeyboardInterrupt (Ctrl-C)
        pass
    
    
def read_cs():
    try:
        while True:
            while not stop:
                
    


def play_motor():
    try:
        while True:
            while not stop:
                LEFT_MOTOR.set_power(50)
                RIGHT_MOTOR.set_power(50)
                
                if 
                

    
siren_thread = threading.Thread(target=play_siren, daemon=True)

siren_thread.start()

"""