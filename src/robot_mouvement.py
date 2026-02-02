from utils import sound
from utils.brick import EV3ColorSensor, EV3UltrasonicSensor, EV3GyroSensor, Motor, reset_brick, TouchSensor, wait_ready_sensors, time
from time import sleep

TOUCH_SENSOR = TouchSensor(1)
GYRO_SENSOR = EV3GyroSensor(4)
US_SENSOR = EV3UltrasonicSensor(2)
COLOR_SENSOR = EV3ColorSensor(3)
MOTOR_LEFT = Motor('D')
MOTOR_RIGHT = Motor('C')
MOTOR_SB = Motor('A')

wait_ready_sensors(True)


def squares_to_distance(squares_from_wall):
    """
    Converts distance in squares into distance from us sensor and wall in cm.
    """
    distance_from_wall = squares_from_wall * 24 + 8
    return distance_from_wall

def move_forward(distance_from_wall):
    """
    Moves robot forward until precised distance from wall.
    """
    
    us_distance = US_SENSOR.get_value()
    
    print(us_distance, distance_from_wall)
    while us_distance > distance_from_wall:
        print(us_distance)
        if us_distance - distance_from_wall <= 5:
            MOTOR_LEFT.set_dps(-100)
            MOTOR_RIGHT.set_dps(-100)
            
        else:
            MOTOR_LEFT.set_dps(-200)
            MOTOR_RIGHT.set_dps(-200)
        
        us_distance = US_SENSOR.get_value()
        
    MOTOR_LEFT.set_dps(0)
    MOTOR_RIGHT.set_dps(0)
    sleep(0.5)
    
    
def release_sandbag():
    MOTOR_SB.set_limits(50, 50)
    MOTOR_SB.set_position_relative(120)
    sleep(2)
    MOTOR_SB.set_limits(50, 150)
    MOTOR_SB.set_position_relative(-120)
    sleep(2)
    MOTOR_SB.set_power(0)
    sleep(.5)
    
def move_to_coordinate(coordinate):
    distance_from_wall = squares_to_distance(5 - coordinate)
    move_forward(distance_from_wall)
    
    
def drotate(direction):
    pass

if __name__ == '__main__':
    print('a')
    #move_forward(squares_to_distance(1))
    move_to_coordinate(3)
    print('b')
    move_to_coordinate(4)
    #reset_brick()