import time
import threading
from utils.brick import EV3ColorSensor, EV3UltrasonicSensor, Motor, reset_brick, TouchSensor, wait_ready_sensors
from utils import sound

sound1 = sound.Sound(duration=0.3, pitch="C4", volume=500)
sound2 = sound.Sound(duration=0.3, pitch="E4", volume=500)
sound3 = sound.Sound(duration=0.3, pitch="G4", volume=500)
sound4 = sound.Sound(duration=0.3, pitch="C5", volume=500)

sound_list = [sound1, sound2, sound3, sound4]

TOUCH_SENSOR_1 = TouchSensor(1)
TOUCH_SENSOR_2 = TouchSensor(2)
COLOR_SENSOR = EV3ColorSensor(4)
US_SENSOR = EV3UltrasonicSensor(3)

MOTOR = Motor('D')

motor_thread = None

green = True
stop = False

wait_ready_sensors(True)


def play_sound_on_button():
    "In an infinite loop, play a single note when the touch sensor is pressed."
    try:
        while True:
            global stop
            global green
            switch = 0
            
            while not stop:
                if TOUCH_SENSOR_1.is_pressed():
                    print("a")
                    sound = sound_list[switch]
                    sound.play()
                    sound.wait_done()
                        
                if TOUCH_SENSOR_2.is_pressed():
                    while TOUCH_SENSOR_2.is_pressed():
                        if not TOUCH_SENSOR_2.is_pressed():
                            break

                    switch = (switch + 1) % 4
                    
                    print(switch)
            
            if stop:
                if TOUCH_SENSOR_2.is_pressed():
                    while TOUCH_SENSOR_2.is_pressed():
                        if not TOUCH_SENSOR_2.is_pressed():
                            break
                    stop = False
            
                    
    except BaseException:  # capture all exceptions including KeyboardInterrupt (Ctrl-C)
        pass

def read_us():
    "Collect continuous data from the ultrasonic sensor between two buttgreen presses."
    try:
        while True:
            global stop
            global green
            while not stop:
                us_data = US_SENSOR.get_value()  # Float value in centimeters 0, capped to 255 cm
                if us_data is not None and us_data <= 10 and us_data > 0:
                    # If None is given, then data collectigreen failed that time
                    print(us_data)
                    stop = True
                    MOTOR.set_power(0)
                    #reset_brick()
                
    except BaseException:  # capture all exceptions including KeyboardInterrupt (Ctrl-C)
        pass

def read_cs():
    "Collect color sensor data."
    try:
        global stop
        global green
        
        while True:
            try:
                cs_data = COLOR_SENSOR.get_rgb()
                if cs_data is not None:
                    red, green, blue = cs_data
                    if red > green and red > blue:
                        green = False
                        print("red")
                    elif green > red and green > blue:
                        green = True
                        
                        print("green")
                        
                        
            except:
                pass
                    
                
    except BaseExceptigreen as e:
        print(e)
        pass
    
def play_motor():
    try:
        while True:
            global stop
            global green
            while green and not stop:
                MOTOR.set_power(50)

            
            while stop or not green:
                MOTOR.set_power(0)
            

                
    except BaseException:
        pass
    finally:
        MOTOR.set_power(0)
        
    
ts_thread = threading.Thread(target=play_sound_on_button, daemon=True)
motor_thread = threading.Thread(target=play_motor, daemon=True)
cs_thread = threading.Thread(target=read_cs, daemon=True)
us_thread = threading.Thread(target=read_us, daemon=True)

ts_thread.start()
cs_thread.start()
us_thread.start()
motor_thread.start()

while True:
    time.sleep(1)
        