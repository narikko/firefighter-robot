import threading
from math import pi
from time import sleep
from siren import play_siren
from utils import sound
from get_colour import get_normalized_color
from utility import align_robot, move_until, rotate_angle
from utils.brick import EV3ColorSensor, EV3UltrasonicSensor, EV3GyroSensor, Motor, reset_brick, TouchSensor, wait_ready_sensors, time
#import k_nn
TOUCH_SENSOR = TouchSensor(1)
GYRO_SENSOR = EV3GyroSensor(3)
US_SENSOR = EV3UltrasonicSensor(2)
COLOR_SENSOR = EV3ColorSensor(4)
MOTOR_LEFT = Motor('D')
MOTOR_RIGHT = Motor('C')
MOTOR_SB = Motor('A')
MOTOR_SL = Motor('B')

MOVE_SPEED = 150
WHEEL_DIAMETER = 4
WHEEL_RADIUS = WHEEL_DIAMETER / 2

stop_event = threading.Event()

grid = [[0 for _ in range(5)] for _ in range(5)]
grid[0][0] = 1
grid[2][3] = -2
grid[2][4] = -1

for i in range(3):
    grid[3][i] = -1

for i in range(2):
    grid[i][2] = -1

grid[1][3] = -1

grid_room2 = [[0 for _ in range(10)] for _ in range(10)]
grid_room2[6][7] = 1

for i in range(3,10):
    grid_room2[5][i] = -1
    grid_room2[4][i] = -1
    
for i in range(6,10):
    grid_room2[i][3] = -1

grid_return = [[0 for _ in range(5)] for _ in range(5)]
grid_return[0][0] = -2
grid_return[3][3] = 1

for i in range(3):
    grid_return[3][i] = -1

grid_return[4][3] = -1

for i in range(2,4):
    grid_return[i][4] = -1
    
for i in range(2,4):
    grid_return[1][i] = -1
    
grid_return[0][2] = -1


deviate = False
color = ""
green_counter = 0
prev_gyro_angle = 0
rel_prev_gyro_angle = 0
gyro_angle = 0
fire_counter = 2   
emergency_stop = False
state = "IN_ROOM2"
direction = "N"
i = 0
distance_from_wall = 0
next_pos = [0,1]
turn = True
obstacle = False
accurate_angle = 0

siren = sound.Sound(duration = 10, pitch="B4", volume=60, mod_f = 0.33, mod_k =120, cutoff = 1)

active_fire = True
print('initializing')
wait_ready_sensors(True)
GYRO_SENSOR.set_mode("abs")


def poll_sensors():
    #play_siren()
    while True:
        global state
        try:
            
            global emergency_stop
            if TOUCH_SENSOR.is_pressed():
                while TOUCH_SENSOR.is_pressed():
                    #print(TOUCH_SENSOR.is_pressed())
                    if not TOUCH_SENSOR.is_pressed():
                        break
                
                #print("i want to stop")
                stop_event.set()
                emergency_stop = True
                num_of_threads = threading.active_count()
                #print(num_of_threads)
                #print(threading.enumerate())
    
            
            global color
            global obstacle
            global green_counter
            
            
            color = get_normalized_color()
            #print(cs_data)

            if color == "green":
                obstacle = True
            
            sleep(0.1)
            global distance_from_wall
            sleep(0.01)
            
            distance_from_wall = US_SENSOR.get_value()
            
            global gyro_angle
            #
            gyro_angle = GYRO_SENSOR.get_abs_measure()
        
            time.sleep(0.01)
            
        except BaseException as e:
            print(e)# capture all exceptions including KeyboardInterrupt (Ctrl-C)
            pass

"""
def play_siren():
    #Play a single note.
    global active_fire
    
    if active_fire:]
        siren.repeat_sound(12, 0)
        siren.play()
        
    else:   
        siren.stop()
        
        
    while active_fire:
        if TOUCH_SENSOR.is_pressed():
            active_fire = False
            siren.stop()
"""

def cm_to_angle(distance):
    angle = distance * 360 / (WHEEL_RADIUS * 2 * pi)
    #print(angle, distance)
    return angle

def move_distance(distance):
    angle = cm_to_angle(distance)
    MOTOR_LEFT.set_limits(100, MOVE_SPEED)
    MOTOR_RIGHT.set_limits(100, MOVE_SPEED)
    MOTOR_LEFT.set_position_relative(-angle)
    MOTOR_RIGHT.set_position_relative(-angle)

def wheel_movement():
    global emergency_stop
    global stop_event
    while True:
        check_emergency_stop()
        global emergency_stop, accurate_angle
        global state
        global grid
        global grid_return
        global grid_room2
        global deviate
        global dia_sign
        global direction
        
        if state == "GOING_TO_ROOM2":
            #dfs(0,0,grid)
            #print('afad')
            #rotate('left')
            #MOTOR_LEFT.set_dps(-200)
            #MOTOR_RIGHT.set_dps(-200)
                
            #time.sleep(2.25) # time it takes to m
            #MOTOR_LEFT.set_dps(0)
            #MOTOR_RIGHT.set_dps(0)
            #time.sleep(1)
            print('yo')
            move_until(52)
            
            
            rotate('right')
            align_robot(accurate_angle)
            
            move_until(30)
            
            
            rotate('left')
            align_robot(accurate_angle)
            
            move_until(27.5) #initially at 35 4 april 02:03
            
            state = "IN_ROOM2"
            
        if state == "IN_ROOM2":
            print("arrived in room 2")
            direction = 'N'
            dfs(6,7,grid_room2)        
            state = "RETURN"
            
        if state == "RETURN":
            print("returning\n")
            dfs(3,3,grid_return)
            break
            
def release_sandbag():
    global fire_counter
    print("Dispensing!")
    MOTOR_SB.set_dps(100)
    time.sleep(1)
    MOTOR_SB.set_power(-12)
    time.sleep(4)
    MOTOR_SB.set_power(0)
    print("Fire put out!")
    fire_counter -= 1
    while color == 'red':
        time.sleep(1)
    print('namir')
        
    if fire_counter <= 0:
        active_fire = False
        

def scan_for_color():
    global accurate_angle
    while True:
        check_emergency_stop()
        rotate_diagonal('right')
        #print('right')
        rotate_diagonal('left')
        #print(gyro_angle)
        #print('left')
        rotate_diagonal('left')
        #print('left')
        rotate_diagonal('right')
        #print('right')
        align_robot(accurate_angle)
        #print(gyro_angle)
        sleep(0.001)
        break
        

def dfs(row, col, grid):
    global direction
    global fire_counter
    global state
    if grid[row][col] == -2:
        return True
    
    adj = get_adjacent(row, col, grid)
    
    #for i in range(len(adj)):
        #print("row", adj[i][0], "col", adj[i][1], grid[adj[i][0]][adj[i][1]])
    
    #print(len(adj))
        
    if fire_counter == 0 and state == "IN_ROOM2":
        print("reset grid")
        return_after_fire(grid)
        grid[5][7] = 0
        fire_counter -= 1
        
    #for i in range(len(adj)):
        #print("row", adj[i][0], "col", adj[i][1], grid[adj[i][0]][adj[i][1]])
    
    grid[row][col] = 1
    
    print("row:" + str(row) + ' ' +"col:" + str(col)+ ' ' + 'grid'+ str(grid[row][col]))
    
    
    print(len(adj))
    
    """
    if len(adj) == 0 and state == "IN_ROOM2":
        reset_grid(grid)
        adj = get_adjacent(row, col, grid)
    """
    
    
    
    for i in range(len(adj)):
        newRow = adj[i][0]
        newCol = adj[i][1]
    
        if grid[newRow][newCol] == -1 or grid[newRow][newCol] == 1:
            continue
        
        start = time.time()
        #print("b")
        print("new row:" + str(newRow) + ' ' + "new col:" + str(newCol)+ ' ' + 'grid'+ str(grid[newRow][newCol]))
        if update_pos(row, newRow, col, newCol, start, grid):
            continue
        print(direction)
        
        if dfs(newRow, newCol, grid):
            return True
    return False
    """
    while True:
        MOTOR_LEFT.set_power(-20)
        MOTOR_RIGHT.set_power(-20)
            
        if distance_from_wall <= last_dist - 20:
            MOTOR_LEFT.set_power(0)
            MOTOR_RIGHT.set_power(0)
            time.sleep(1)
            break
     """       
    

def get_adjacent(row, col, grid):
    global state
    adj = []

    dRow = [1, 0, 0, -1]
    dCol = [0, 1, -1, 0]
    
    if state == 'IN_ROOM2':
        dRow = [0, 1, 0, -1]
        dCol = [1, 0, -1, 0]
    
    for i in range(len(dRow)):
        newRow = row + dRow[i]
        newCol = col + dCol[i]
        
        if cell_exists(newRow, newCol, grid):
            validAdj = []
            validAdj.append(newRow)
            validAdj.append(newCol)
            adj.append(validAdj)
        
    return adj
        

def cell_exists(row, col, grid):
    return row >= 0 and row < len(grid) and col >= 0 and col < len(grid[0])
    
    
def rotate(direction, speed = 100):
    global prev_gyro_angle, accurate_angle
    global gyro_angle
    global fire_counter
    sign = -1
    if direction == 'left':
        sign = 1
        accurate_angle -= 90
    else:
        accurate_angle += 90
    MOTOR_LEFT.set_dps(speed * sign)
    MOTOR_RIGHT.set_dps(-speed * sign)
    
    #print(color)
    
    #time.sleep(10)
    
    
    while True:
        check_emergency_stop()
        #if emergency_stop:
            #break
        #print("p")
        sleep(0.010)
        #print(gyro_angle)
        if color == "red" and fire_counter > 0:
            MOTOR_LEFT.set_dps(0)
            MOTOR_RIGHT.set_dps(0)
            #time.sleep(0.5)
            #MOTOR_LEFT.set_dps(speed*-sign)
            #MOTOR_RIGHT.set_dps(-speed*-sign)
            time.sleep(0.2)
            #print('pyt')
            MOTOR_LEFT.set_dps(speed + 50)
            MOTOR_RIGHT.set_dps(speed + 50)
            time.sleep(0.5)
            MOTOR_LEFT.set_power(0)
            MOTOR_RIGHT.set_power(0)
            release_sandbag()
            time.sleep(0.1)
        else:
            #print("o")
            MOTOR_LEFT.set_dps(speed * sign)
            MOTOR_RIGHT.set_dps(-speed * sign)
            
        if type(gyro_angle) == int:
            #print("q")
            if abs(gyro_angle - prev_gyro_angle) >= 60:
                MOTOR_LEFT.set_dps(speed * sign)
                MOTOR_RIGHT.set_dps(-speed * sign)#it was set at set_power but the speed value was 100
                    
            if abs(gyro_angle - prev_gyro_angle) >= 80:
                MOTOR_LEFT.set_dps(30*sign)
                MOTOR_RIGHT.set_dps(-30 *sign)
                
            if abs(gyro_angle - prev_gyro_angle) >= 90:
                prev_gyro_angle = gyro_angle
                MOTOR_LEFT.set_power(0)
                MOTOR_RIGHT.set_power(0)
                time.sleep(0.3)
                #print('rotating', gyro_angle)
                break
            
def rotate_diagonal(direction, speed = 150):
    try:
        global color
        global re_prev_gyro_angle
        global gyro_angle
        global fire_counter
        dia_sign = 1
        if direction == 'left':
            dia_sign = -1
        
        #print(color)
        
        MOTOR_LEFT.set_dps(300 * dia_sign)
        MOTOR_RIGHT.set_dps(-300 * dia_sign)
        
        rel_prev_gyro_angle = GYRO_SENSOR.get_value()
        
        #print("Rotate diagonal")
        
        
        while True:
            #check_emergency_stop()
            #if emergency_stop:
                #break
            #print(47)
            sleep(0.001)
            if color == "red" and fire_counter > 0:
                MOTOR_LEFT.set_dps(0)
                MOTOR_RIGHT.set_dps(0)
                time.sleep(0.5)
                #MOTOR_LEFT.set_dps(speed*-dia_sign)
                #MOTOR_RIGHT.set_dps(-speed*-dia_sign)
                #time.sleep(0.5)
                MOTOR_LEFT.set_dps(speed + 50)
                MOTOR_RIGHT.set_dps(speed + 50)
                time.sleep(0.5)
                MOTOR_LEFT.set_power(0)
                MOTOR_RIGHT.set_power(0)
                release_sandbag()
                time.sleep(2)
                MOTOR_LEFT.set_dps(-speed - 50)
                MOTOR_RIGHT.set_dps(-speed - 50)
                time.sleep(0.5)
            else:
                #print(48)
                sleep(0.001)
                MOTOR_LEFT.set_dps(speed * dia_sign)
                MOTOR_RIGHT.set_dps(-speed * dia_sign)
            #print(49)
            sleep(0.001)
            if gyro_angle is not None:
                #print(50)
                sleep(0.001)
                if abs(gyro_angle - rel_prev_gyro_angle) >= 20:
                    MOTOR_LEFT.set_dps(60 * dia_sign)
                    MOTOR_RIGHT.set_dps(-60 * dia_sign)
                        
                if abs(gyro_angle - rel_prev_gyro_angle) >= 30:
                    MOTOR_LEFT.set_dps(30 * dia_sign)
                    MOTOR_RIGHT.set_dps(-30 * dia_sign)
                    
                if abs(gyro_angle - rel_prev_gyro_angle) >= 40:
                    prev_gyro_angle = gyro_angle
                    MOTOR_LEFT.set_power(0)
                    MOTOR_RIGHT.set_power(0)
                    time.sleep(0.01)  #was 0.05!
                    break
            

    except BaseException as e:
        print(e)


def update_pos(row, newRow, col, newCol, start, grid):
    global distance_from_wall, accurate_angle
    global direction
    global last_dist
    
    if direction == 'E':
        if newRow - row == 1:
            rotate('left')
            direction = 'N'
            align_robot(accurate_angle)
        if newRow - row == -1:
            rotate('right')
            direction = 'S'
            align_robot(accurate_angle)
        if newCol - col == -1:
            rotate('left')
            align_robot(accurate_angle)
            rotate('left')
            align_robot(accurate_angle)
            direction = 'W'
                      
    elif direction == 'W':
        if newRow - row == -1:
            rotate('left')
            direction = 'S'
            align_robot(accurate_angle)
        if newRow - row == 1:
            rotate('right')
            direction = 'N'
            align_robot(accurate_angle)
        if newCol - col == 1:
            rotate('right')
            align_robot(accurate_angle)
            rotate('right')
            align_robot(accurate_angle)
            direction = 'E'
                        
    elif direction == 'N':
        if newCol - col == -1:
            rotate('left')
            direction = 'W'
            align_robot(accurate_angle)
        if newCol - col == 1:
            #print("j")
            rotate('right')
            direction = 'E'
            align_robot(accurate_angle)
        if newRow - row == -1:
            rotate('left')
            align_robot(accurate_angle)
            rotate('left')
            align_robot(accurate_angle)
            direction = 'S'
                
        
    elif direction == 'S':
        if newCol - col == 1:
            rotate('left')
            direction = 'E'
            align_robot(accurate_angle)
        if newCol - col == -1:
            rotate('right')
            direction = 'W'
            align_robot(accurate_angle)  # can simplify
        if newRow - row == -1:
            rotate('left')
            rotate('left')
            direction = 'N'
    
    align_robot(accurate_angle)
    time.sleep(0.5)
    #last_dist = US_SENSOR.get_value()
    #print(last_dist)
    
    #move_distance(3)
    time.sleep(0.1)
    print("c")
    
    dist = 0
    max_dist = 12
    while True:
        #print("x")
        #check_emergency_stop()
        global obstacle
        sleep(0.001)
        #print(state)
        if state == "IN_ROOM2":
            sleep(0.001)
            
            if (newCol == 9 and newRow == 6):
                max_dist = 10
            elif (newRow == 9):
                max_dist = 9
            
            sleep(0.001)
            if dist >= max_dist:
                print("time to go to next cell")
                sleep(0.001)
                #print("A")
                #last_dist = distance_from_wall
                MOTOR_LEFT.set_power(0)
                MOTOR_RIGHT.set_power(0)
                time.sleep(0.1)
                break
            
            if fire_counter > 0:
                sleep(0.001)
                scan_for_color()
            align_robot(accurate_angle)
            #print('accurate and gyro angle:', accurate_angle, "+", gyro_angle)
            sleep(0.001)
            
            if obstacle and fire_counter > 0:
                sleep(0.001)
                print("dist to go back", dist + max_dist)
                obstacle = False
                move_distance(-(dist + max_dist))
                sleep(0.5)
                grid[newRow][newCol] = -1
                return True
            
            sleep(0.001)   
            
            #print("w")
            
            move_distance(3)
            dist += 3
            print("dist", dist)
            
            time.sleep(0.5) # time it takes to move one sticker
            #print('a')
            sleep(0.001)
            

def check_emergency_stop():
    if stop_event.is_set():
            reset_brick()
            exit()
            pass
            
try:
    sensor_thread.join()
    wheel_thread.join()
    pass
    print('threads stopped')

except BaseException:
    pass
        
def reset_grid(grid):
    for i in range(6,10):
        for j in range(4,10):
            if grid[i][j] == 1:
                grid[i][j] = 0
                
def return_after_fire(grid):
    for i in range(6,10):
        for j in range(4,10):
            if grid[i][j] == 1:
                grid[i][j] = 0
            elif grid[i][j] == 0:
                grid[i][j] = 1
    
        
sensor_thread = threading.Thread(target=poll_sensors, daemon=True)
#siren_thread = threading.Thread(target=play_siren, daemon=True)
wheel_thread = threading.Thread(target=wheel_movement, daemon=True)
#sb_thread = threading.Thread(target=release_sandbag, daemon=True)
try:
    sensor_thread.start()
#siren_thread.start()
    wheel_thread.start()
#sb_thread.start()

    #move_distance(-18)
except BaseException as e:
    print(e)

#dfs(6,7, grid_room2)
'''
print("dispensing?")
MOTOR_SB.set_power(20)
print("fuck you")
'''

