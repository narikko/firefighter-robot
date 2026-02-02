# DFS Fire Search

# Modules
from time import sleep, time
from utils.brick import EV3ColorSensor, EV3UltrasonicSensor, EV3GyroSensor, \
     TouchSensor, Motor, wait_ready_sensors, reset_brick
from utils import sound
from get_colour import get_colour

# Constants
ROTATE_SPEED = 120
ALIGN_SPEED = 30
SCAN_SPEED = 50
SLEEP_TIME = 0.1
STICKER_LENGTH = 2.4
MOTOR_SPEED = 350
CM_PER_SQUARE = 24
US_REL_TO_CENTER = 8
ANGLE_TOLERANCE = 0
POLLING_RATE = 0.01
US_TOLERANCE = 0.3
REFERENCE_ANGLE = 0

# Ports
US = EV3UltrasonicSensor(2)
GS = EV3GyroSensor(3)
TS = TouchSensor(1)
CS = EV3ColorSensor(4)
ML = Motor('D')
MR = Motor('C')
SB = Motor('A')
wait_ready_sensors()

# Initial conditions
current_position = (0, 0)
priority = [1, 0, 2, 3] # 0 = N, 1 = W, 2 = E, 3 = S
current_direction = 'N'
position_stack = list()
start_time = time()

# Room 2 map
MAP = {(3, 5): [None, None, (3.5, 5), (3, 4.5)],
       (3.5, 5): [None, (3, 5), (4, 5), (3.5, 4.5)],
       (4, 5): [None, (3.5, 5), (4.5, 5), (4, 4.5)],
       (4.5, 5): [None, (4, 5), (5, 5), (4.5, 4.5)],
       (5, 5): [None, (4.5, 5), None, (5, 4.5)],
       (3, 4.5): [(3, 5), None, (3.5, 4.5), (3, 4)],
       (3.5, 4.5): [(3.5, 5), (3, 4.5), (4, 4.5), (3.5, 4)],
       (4, 4.5): [(4, 5), (3.5, 4.5), (4.5, 4.5), (4, 4)],
       (4.5, 4.5): [(4.5, 5), (4, 4.5), (5, 4.5), (4.5, 4)],
       (5, 4.5): [(5, 5), (4.5, 4.5), None, (5, 4)],
       (3, 4): [(3, 4.5), None, (3.5, 4), None],
       (3.5, 4): [(3.5, 4.5), (3, 4), (4, 4), None],
       (4, 4): [(4, 4.5), (3.5, 4), (4.5, 4), (4, 3.5)],
       (4.5, 4): [(4.5, 4.5), (4, 4), (5, 4), None],
       (5, 4): [(5, 4.5), (4.5, 4), None, None],
       (4, 3.5): [(4, 4), None, (4, 3), None],
       (4, 3): [(4, 3.5), None, None, None]}

# (1, 2), (2, 2), (3, 2)
# (1, 1), (2, 1), (3, 1)

MAP = {(1, 1): [(1, 2), None, (2, 1), None],
       (1, 2): [None, None, (2, 2), (1, 1)],
       (2, 1): [(2, 2), (1, 1), (3, 1), None]
       (2, 2): [None, (1, 2), (3, 2), (2, 1)]
       (3, 1): [(3, 2), (2, 1), None, None]
       (3, 2): [None, (2, 2), None, (3, 1)]}



def rotate_angle(relative_angle):
    """
    Rotates the robot around its center.
    
    Will add acceleration.
    """
    global gs_angle
    #print('rotating', relative_angle)
    gs_angle = GS.get_abs_measure()
    new_angle = gs_angle + relative_angle
    
    error = abs(gs_angle - new_angle)
    
    while abs(error) > ANGLE_TOLERANCE:
        # Rotate left
        if new_angle < gs_angle:
            ML.set_dps(ROTATE_SPEED)
            MR.set_dps(-ROTATE_SPEED)
            
        # Rotate right
        elif new_angle > gs_angle:
            ML.set_dps(-ROTATE_SPEED)
            MR.set_dps(ROTATE_SPEED)
        
        # Polling
        gs_angle = GS.get_abs_measure()
        while gs_angle == None:
            gs_angle = GS.get_abs_measure()
            print('gs_angle = None')
        error = abs(gs_angle - new_angle)
        sleep(POLLING_RATE)
        
    ML.set_dps(0)
    MR.set_dps(0)
    sleep(SLEEP_TIME)


def position_displacement(displacement):
    """
    Returns displaced position.
    """
    
    global current_position
    
    new_x = round(current_position[0] + displacement[0], 1)
    new_y = round(current_position[1] + displacement[1], 1)
    new_position = (new_x, new_y)
    #print('pos dis', current_position, displacement, new_position)
    return new_position


def block_path(blocked_coordinate):
    """
    Removes given path from map.
    """
    print('blocked', current_position, blocked_coordinate)
    for index in range(4):
        if MAP[current_position][index] == blocked_coordinate:
            MAP[current_position][index] = None


def move_until(new_distance):
    """
    Adjusts robot position to wall.
    """
    print('move until', new_distance)
    us_distance = US.get_value()
    error = abs(us_distance - new_distance)
    while error > US_TOLERANCE:
        print(us_distance)
        if us_distance > new_distance:
            ML.set_dps(-MOTOR_SPEED)
            MR.set_dps(-MOTOR_SPEED)
        elif us_distance < new_distance:
            ML.set_dps(MOTOR_SPEED)
            MR.set_dps(MOTOR_SPEED)
            
        # Polling
        us_distance = US.get_value()
        error = abs(us_distance - new_distance)
        sleep(POLLING_RATE)
        
    ML.set_dps(0)
    MR.set_dps(0)
    sleep(SLEEP_TIME)
    

def find_direction(next_position):
    
    global current_position
    x_difference = next_position[0] - current_position[0]
    y_difference = next_position[1] - current_position[1]
    
    # Check valid direction
    if x_difference != 0 and y_difference != 0:
        raise ValueError('Can only move in x or y direction!')
    
    # Moving in y direction
    if x_difference == 0:
        if y_difference > 0:
            direction = 'N'
        else:
            direction = 'S'
            
    # Moving in x direction
    elif y_difference == 0:
        if x_difference > 0:
            direction = 'E'
        else:
            direction = 'W'
    
    # Return direction
    print('find direction',
          current_direction, direction, current_position, next_position)
    return direction
    
#def is_valid_direction(direction):
#    is_valid_direction = (direction == 'N' or direction == 'S' or
#                          direction == 'W' or direction == 'E')
#    return is_valid_direction
def align_robot(align_angle):
    
    while True:
        sleep(0.001)
        gs_angle = GS.get_abs_measure()
        if type(gs_angle) != None:
            break
    
    #print('aligning... initial_angle:', gs_angle)
    error = gs_angle - align_angle
    #print("aligning in progress")
    
    while gs_angle != align_angle:
        sleep(0.001)
        if gs_angle > align_angle and type(gs_angle) == int:
            ML.set_dps(ALIGN_SPEED)
            MR.set_dps(-ALIGN_SPEED)

        elif gs_angle < align_angle and type(gs_angle) == int:
            ML.set_dps(-ALIGN_SPEED)
            MR.set_dps(ALIGN_SPEED)
        else:
            print('align error', gs_angle)
            
        gs_angle = GS.get_abs_measure()
    
        #print(gs_angle)
        
    ML.set_dps(0)
    MR.set_dps(0)
    
    gs_angle = GS.get_abs_measure()
    #print('final_angle', gs_angle)
    
    

    



def is_opposite_direction(next_direction):
    is_opposite_direction = (
        (current_direction == 'N' and next_direction == 'S') or
        (current_direction == 'S' and next_direction == 'N') or
        (current_direction == 'W' and next_direction == 'E') or
        (current_direction == 'E' and next_direction == 'W'))

    return is_opposite_direction


def is_clockwise(next_direction):
    is_clockwise = (
        (current_direction == 'N' and next_direction == 'E') or
        (current_direction == 'E' and next_direction == 'S') or
        (current_direction == 'S' and next_direction == 'W') or
        (current_direction == 'W' and next_direction == 'N'))
    is_anticlockwise = (
        (current_direction == 'N' and next_direction == 'W') or
        (current_direction == 'W' and next_direction == 'S') or
        (current_direction == 'S' and next_direction == 'E') or
        (current_direction == 'E' and next_direction == 'N'))
    
    if not is_clockwise and not is_anticlockwise:
        raise ValueError('Directions are neither clockwise or anticlockwise!')
    
    return is_clockwise


def rotate_towards(next_position, backwards = False):
    
    global current_direction
    
    next_direction = find_direction(next_position)
    
    # Return if robot is already facing the correct direction
    if current_direction == next_direction:
        if backwards:
            rotate_angle(180)
        return
    
    # If directions are opposite
    elif is_opposite_direction(next_direction):
        # Rotate 180
        if not backwards:
            rotate_angle(180)
        
    elif is_clockwise(next_direction):
        rotate_angle(90)
    else:
        rotate_angle(-90)
    print(current_direction, 'rotate towards', next_direction)
    current_direction = next_direction
    
#    else:
#        raise ValueError('Cannot rotate towards ' + str(direction) + '!')
    

def move_to_coordinate(next_position, backwards = False):
    """
    Moves to adjacent coordinate.
    """
    
    global current_position
    global current_direction
    print(current_position, 'move to', next_position)
    
    rotate_towards(next_position, backwards)
    
    if current_direction == 'N' or (current_direction == 'S' and backwards):
        new_distance = 120 - (next_position[1] * CM_PER_SQUARE +
                              US_REL_TO_CENTER)
        print('move to', next_position, new_distance)
        
    elif current_direction == 'S' or (current_direction == 'N' and backwards):
        new_distance = next_position[1] * CM_PER_SQUARE - US_REL_TO_CENTER
        
    elif current_direction == 'W' or (current_direction == 'E' and backwards):
        new_distance = next_position[0] * CM_PER_SQUARE - US_REL_TO_CENTER
        
    elif current_direction == 'E' or (current_direction == 'W' and backwards):
        new_distance = 120 - (next_position[0] * CM_PER_SQUARE +
                              US_REL_TO_CENTER)
        
        
    # Move distance and update position
    move_until(round(new_distance, 1))
        
    current_position = next_position
    
    # Mark current position as visited
    #visited_positions.append(current_position)
    
    
def scan(relative_angle):
    """
    Scan for fires and for obstacles. Extinguishes fires and returns if there
    are obstacles in the way.
    """
    print('scan')
    obstacle_detected = False
    obstacle_angle = None
    
    
    gs_angle = GS.get_abs_measure()
    new_angle = gs_angle + relative_angle
    error = abs(gs_angle - new_angle)
    
    while error > ANGLE_TOLERANCE:
        # Rotate left
        if new_angle < gs_angle:
            ML.set_dps(SCAN_SPEED)
            MR.set_dps(-SCAN_SPEED)
            
        # Rotate right
        if new_angle > gs_angle:
            ML.set_dps(-SCAN_SPEED)
            MR.set_dps(SCAN_SPEED)
        
        # Polling
        gs_angle = GS.get_abs_measure()
        cs_color = get_colour()
        error = abs(gs_angle - new_angle)
        sleep(POLLING_RATE)
        
        if cs_color == 'green':
            print('green')
            obstacle_detected = True
            obstacle_angle = abs(error)
        
        if cs_color == 'red':
            # Stop
            print('red')
            ML.set_dps(0)
            MR.set_dps(0)
            sleep(SLEEP_TIME)
            
            # Move backwards
            ML.set_dps(200)
            MR.set_dps(200)
            sleep(1)
            
            release_sandbag()
            sleep(SLEEP_TIME)
            
            # Move forward
            ML.set_dps(-200)
            MR.set_dps(-200)
            sleep(1)
            
            # Stop
            ML.set_dps(0)
            MR.set_dps(0)
            sleep(SLEEP_TIME)
           
    ML.set_dps(0)
    MR.set_dps(0)
    sleep(SLEEP_TIME)
    
    return obstacle_detected, obstacle_angle
    

def sweep_path(next_position):
    print('sweep')
    obstacle_left = False
    obstacle_right = False
    next_direction = find_direction(next_position)
    for times in range(1, 6):
    
        increment = 1 / 10 # 5 stickers per position
        # N direction
        if next_direction == 'N':
            increment_position = position_displacement((0, increment))
        # N direction
        elif next_direction == 'S':
            increment_position = position_displacement((0, -increment))
        # N direction
        elif next_direction == 'W':
            increment_position = position_displacement((-increment, 0))
        # N direction
        elif next_direction == 'E':
            increment_position = position_displacement((increment, 0))

        move_to_coordinate(increment_position)
        
        # Scan for obstacles
        if not obstacle_left:  # and last_obstacle_index + 2 < index:
            obstacle_left, obstacle_left_angle = scan(-90)
            rotate_angle(90)

        if not obstacle_right:  # and last_obstacle_index + 2 < index:
            obstacle_right, obstacle_right_angle = scan(90)
            rotate_angle(-90)
            
        # Retreat if there is an obstacle on the way    
        
        if not obstacle_left_angle == None and obstacle_left_angle < 20:
            return False
        if not obstacle_right_angle == None and obstacle_right_angle < 20 :
            return False
        
    # Area cleared
    return True
            

def path_to_next_position(priority):
    """
    Visit unexplored nearby coordinate. 
    """
    print('path')
    global current_position
    area_clear = False
    
    while not area_clear:
        # Find next destination
        for index in priority:
            print(MAP[current_position][index], index)
            if (MAP[current_position][index] == None or
                MAP[current_position][index] in position_stack):
                print(MAP[current_position][index], 'cannot')
                continue
            
            # Sweep path of destination
            previous_position = current_position
            next_position = MAP[current_position][index]
            print('sweep', next_position)
            area_clear = sweep_path(next_position)
            
            if area_clear:
                print('clear')
                position_stack.append(current_position)
                #current_position = MAP[current_position][index]
                return True
            
            # Mark path as inaccessible
            else:
                MAP[past_position][index] = None
                print('inaccessible')
            
            # Move by sticker length (5 stickers by unit)
        
        print('path: backtrack')
        # If not able to find path, Return to previous position and block previous path (dead-end)
        blocked_path = current_position
        current_position = position_stack.pop()
        block_path(blocked_path)
        
        move_to_coordinate(current_position, True)
        
        return False
        

def fire_search(fire_count, start_time, priority):
    """
    Add states?
    """
    # Start
    time_elapsed = time() - start_time
    dead_end = False
    
    # Search for fires if there is enough time
    while fire_count > 0 and time_elapsed < 150:
        
        # Set pathing priorities
        if MAP[current_position][1] == 4 and dead_end:
            priority = [3, 1, 0, 2]
            
        #if MAP[current_position][1] == 3 and dead_end:
            priority = [0, 2, 3, 1]
        
        dead_end = not path_to_next_position(priority)
        
        # Timer
        time_elapsed = time() - start_time
    
    go_to_exit()


def go_to_exit():
    for coordinate in range(len(position_stack)):
        backtrack_position = position_stack.pop()
        move_to_coordinate(backtrack_position, True)
        
        
if __name__ == '__main__':
    move_until(52)
    rotate_angle(90)
    move_until(30)
    rotate_angle(-90)
    #move_until(30)
    align_robot(accurate_angle)
    current_position = (0, 0)
    fire_search(2, start_time, priority)
    gs_angle = GS.get_abs_measure()
    print(gs_angle)
