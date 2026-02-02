# Import modules
from utils import sound
from time import sleep
from utils.brick import EV3GyroSensor, Motor, wait_ready_sensors, EV3UltrasonicSensor, EV3ColorSensor
from get_color import get_normalized_color
from math import pi

# Initialize sensors
GS = EV3GyroSensor(1)
CS = EV3ColorSensor(3)
US = EV3UltrasonicSensor(4)
LM = Motor('C')
RM = Motor('B')
SM = Motor('A')
wait_ready_sensors()

# Initialize values
distance_stack = []
rotation_stack = []
direction_stack = []
target_direction = 0
#fire_counter = 2
active_fire = True
siren = sound.Sound(duration = 2, pitch="B4", volume=80, mod_f = 0.5, mod_k = 500, cutoff = 1)

# Constants
MOVE_SPEED = 150
WHEEL_DIAMETER = 4
WHEEL_RADIUS = WHEEL_DIAMETER / 2

def play_siren():
    """Play a single note."""

    
    siren.repeat_sound(60, 0)
    siren.play()


def stop_siren():
    siren.stop()
    
    
def move_until(target_distance, max_speed = 350, min_speed = 100, Kp = 30.0, Ki = 100.0):
    """
    Adjusts robot position to wall.
    """
    us_distance = US.get_value()
    error = target_distance - us_distance
    
    initial_distance = us_distance
    distance_travelled = abs(us_distance - initial_distance)
    
    # Set tolerance
    while abs(error) >= 0.5:
        
        # Calculate proportional speed
        proportional_speed = Kp * abs(error)
        start_speed = Ki * distance_travelled + 100
        speed = min(max(min(proportional_speed, max_speed), min_speed), start_speed)
        
        
        # Move forward
        if us_distance > target_distance:
            LM.set_dps(-speed)
            RM.set_dps(-speed)
            
        # Move backward   
        elif us_distance < target_distance:
            LM.set_dps(speed)
            RM.set_dps(speed)
        
        # Update sensor values
        sleep(0.01)
        us_distance = US.get_value()
        #while us_distance == 0:
        #    us_distance = US.get_value()
        if __name__ == '__main__':
            print(us_distance)
        error = target_distance - us_distance
        distance_travelled = abs(us_distance - initial_distance)
    
    # Stop motor
    LM.set_dps(0)
    RM.set_dps(0)
    sleep(0.1)
    
    # Report
    print('Moving until', target_distance, 'and current distance is', str(us_distance) + '.')


def rotate(relative_angle, max_rotate_speed = 150, min_rotate_speed = 30,
           Kp = 10.0, Kd = 70.0, backtrack = False, nswe_direction = None):
    """
    Rotates given angle.
    """
    
    # Update robot angle
    global target_direction
    target_direction += relative_angle
    
    # Get GS value and new direction
    current_direction = GS.get_abs_measure() 
    
    # Initialize errors
    error = target_direction - current_direction
    previous_error = error
    
    # Stop when the error is 0
    while abs(error) > 0:
        
        # Calculate rotation speed
        proportional_speed = Kp * abs(error)
        derivative_speed = Kd * (error - previous_error)
        rotate_speed = proportional_speed + derivative_speed
        rotate_speed = max(min(rotate_speed, max_rotate_speed),
                           min_rotate_speed)
        previous_error = error  # Update previous error for derivative speed
        
        # Rotate left
        if target_direction < current_direction:
            LM.set_dps(rotate_speed)
            RM.set_dps(-rotate_speed)
            
        # Rotate right
        elif target_direction > current_direction:
            LM.set_dps(-rotate_speed)
            RM.set_dps(rotate_speed)
            
        # Update sensor values
        sleep(0.01)
        current_direction = GS.get_abs_measure()
        while current_direction == None:
            current_direction = GS.get_abs_measure()
            print('Gyro returning none!')
        error = target_direction - current_direction
    
    # Stop motors    
    LM.set_dps(0)
    RM.set_dps(0)
    
    sleep(0.1)
    
    # Record values for backtracking
    us_distance = US.get_value()
    current_direction = GS.get_abs_measure()
    if backtrack:
        distance_stack.append(us_distance)
        rotation_stack.append(relative_angle)
        if nswe_direction != None:
            direction_stack.append(nswe_direction)
        
    # Correct self
    if current_direction != target_direction:
        #print(current_direction, target_direction)
        rotate(0)
        
    # Print status
    #print('Rotation of', relative_angle, 'degrees complete!',
    #      'Final robot direction is', str(current_direction) + '.')
    
        
def scan(relative_angle, max_rotate_speed = 250, min_rotate_speed = 80,
           Kp = 12.5, Kd = 5):
    """
    Rotates given angle while scanning for obstacles and fires.
    """
    global fire_counter
    # Initialize values
    num_fire = 0
    num_obstacle = 0
    
    # Update GS and target angle
    global target_direction
    target_direction += relative_angle
    current_direction = GS.get_abs_measure() 
    
    # Initialize values
    error = target_direction - current_direction
    previous_error = error
    cs_color = get_normalized_color()
    num_obstacle = 0
    num_fire = 0
    fire_detected = False
    obstacle_detected = False
    
    # Stop when the error is 0
    while abs(error) > 0:
        
        # Calculate rotation speed
        proportional_speed = Kp * abs(error)
        derivative_speed = Kd * (error - previous_error)
        rotate_speed = proportional_speed + derivative_speed
        rotate_speed = max(min(rotate_speed, max_rotate_speed),
                           min_rotate_speed)
        previous_error = error  # Update previous error for derivative speed
        
        # Rotate left
        if target_direction < current_direction:
            LM.set_dps(rotate_speed)
            RM.set_dps(-rotate_speed)
            
        # Rotate right
        elif target_direction > current_direction:
            LM.set_dps(-rotate_speed)
            RM.set_dps(rotate_speed)
            
        # Scan for obstacles
        if cs_color == 'green':
            obstacle_detected = True
            num_obstacle = 1
        
        # Scan for fires
        if cs_color == 'red':
            num_fire += 1
            fire_detected = True
            
            # Stop robot
            LM.set_dps(0)
            RM.set_dps(0)
            sleep(0.1)
            
            # Move back and release sandbag
            move_distance(-5)
            release_sandbag()
            #fire_counter -= 1
            
            #Move back to original position
            move_distance(5)
            sleep(0.05)
            
        # Update sensor values
        sleep(0.01)
        current_direction = GS.get_abs_measure()
        while current_direction == None:
            current_direction = GS.get_abs_measure()
            print('Gyro returning none!')
        cs_color = get_normalized_color()
        error = target_direction - current_direction
        
    # Stop motors
    LM.set_dps(0)
    RM.set_dps(0)
    sleep(0.1)
    
    # Print status
    current_direction = GS.get_abs_measure()
    #print('Scanning', relative_angle, 'degrees complete!',
    #      'Final robot direction is', str(current_direction) + '.',
    #      num_obstacle, 'obstacles detected and', num_fire, 'fires put out!')
    
    return fire_detected, obstacle_detected
   


def backtrack():
    global distance_stack, rotation_stack, direction_stack
    if len(distance_stack) != 0 and len(rotation_stack) != 0:
        
        # Collect last movements
        distance = distance_stack.pop()
        rotation = rotation_stack.pop()
        nswe_direction = direction_stack.pop()
        
        # Reverse movement
        move_until(distance)
        rotate(-rotation)
    
        # Backtracking done
        print('Backtracking once!')
        #if __name__ == 'software_flow2':
            
        #direction = nswe_direction
        return nswe_direction
    else:
        print('Failed to backtrack')
        return False    

def return_to_entrance():
    """
    Need to record distance after each rotation.
    Need to reset recordings.
    """
    global distance_stack, rotation_stack
    while len(distance_stack) != 0 and len(rotation_stack) != 0:
        
        # Collect last movements
        distance = distance_stack.pop()
        rotation = rotation_stack.pop()
        
        # Reverse movement
        move_until(distance)
        rotate(-rotation)
    
    # Backtracking done
    print('Back to entrance!')
    
def go_to_room_2():
    move_until(52)
    rotate(90)
    move_until(30)
    rotate(-90)
    move_until(28)
    print('We are in room 2!')


def return_to_base():
    move_until(56)
    rotate(90)
    move_until(102)
    rotate(-90)
    move_until(102)
    print('Back to base!')
    
    
def cm_to_angle(distance):
    angle = distance * 360 / (WHEEL_RADIUS * 2 * pi)
    #print(angle, distance)
    return angle


def move_distance(distance, speed = 300):
    angle = cm_to_angle(distance)
    #LM.set_position_kp(5)
    #RM.set_position_kp(5)
    LM.set_limits(100, speed)
    RM.set_limits(100, speed)
    LM.set_position_relative(-angle)
    RM.set_position_relative(-angle)
    
    # Stop robot
    sleep(0.05)
    LM.wait_is_stopped()
    RM.wait_is_stopped()
    LM.set_power(0)
    RM.set_power(0)
    sleep(0.05)
    

    
def release_sandbag():
    #global fire_counter
    #global active_fire

    SM.set_dps(150)
    sleep(0.5)
    SM.set_power(0)
    sleep(0.1)
    
    SM.set_dps(-1000)
    sleep(0.5)
    
    SM.set_power(0)
    sleep(1.5)
   
    #print("Fire put out!", fire_counter, 'fire remaining')
    #fire_counter -= 1
        
    #if fire_counter <= 0:
        #siren.stop()
        
    
if __name__ == '__main__':
    #move_distance(5)
    #move_distance(-5)
    #scan(-40)
    #scan(80)
    #scan(-40)
    #rotate(0)
    #rotate(0)
    #rotate(90, backtrack = True)
    #move_until(30)
    #rotate(-90, backtrack = True)
    move_until(102)
    #return_to_base()
    #go_to_room_2()
    #move_until(10)
    pass
