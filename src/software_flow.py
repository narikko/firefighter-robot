import threading
from siren import play_siren
from utils import sound
from utils.brick import EV3ColorSensor, EV3UltrasonicSensor, EV3GyroSensor, Motor, reset_brick, TouchSensor, wait_ready_sensors, time
#import k_nn
from direction import direction
import threading


from get_colour import get_colour


TOUCH_SENSOR = TouchSensor(1)
GYRO_SENSOR = EV3GyroSensor(4)
US_SENSOR = EV3UltrasonicSensor(2)
COLOR_SENSOR = EV3ColorSensor(3)
MOTOR_LEFT = Motor('D')
MOTOR_RIGHT = Motor('C')
MOTOR_SB = Motor('A')
wait_ready_sensors()
# MOTOR_SL = Motor('D')

grid = [[0 for _ in range(5)] for _ in range(5)]
grid[0][0] = 1
grid[3][2] = -2
grid[4][2] = -1

for i in range(3):
    grid[i][3] = -1

for i in range(2):
    grid[2][i] = -1

for i in range(2, 5):
    grid[i][1] = -1

grid_room2 = [[0 for _ in range(10)] for _ in range(10)]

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
dia_sign = 1
color = ""
prev_gyro_angle = 0
gyro_angle = 0
fire_counter = 2
emergency_stop = False
state = "IN_ROOM2"
direction = "N"
i = 0
distance_from_wall = 0
next_pos = [0,1]
turn = True

stop_event = threading.Event()

active_fire = True

wait_ready_sensors(True)
GYRO_SENSOR.set_mode("abs")


def poll_sensors():
    global stop_event
    play_siren()
    while True:
        check_emergency_stop()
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
                print(num_of_threads)
                print(threading.enumerate())
               
            
            global color
            
            color = get_colour()
            print(color)
            
            global distance_from_wall
            
            distance_from_wall = US_SENSOR.get_value()
            
            global gyro_angle
            #
            gyro_angle = GYRO_SENSOR.get_abs_measure()
        
            time.sleep(0.15)
            
        except BaseException as e:  # capture all exceptions including KeyboardInterrupt (Ctrl-C)
            print('ERROR!', e)
            pass
       


"""def play_siren():
    #Play a single note.
    global active_fire
    
    if active_fire:
        siren.repeat_sound(12, 0)
        siren.play()
        
    else:   
        siren.stop()
        
        
    while active_fire:
        if TOUCH_SENSOR.is_pressed():
            active_fire = False
            siren.stop()"""
                

def wheel_movement():
    global emergency_stop
    global stop_event
    
    
    while True:
        check_emergency_stop()
        print('im in the loop 1')
        time.sleep(.2)
        global state
        global grid
        global grid_return
        global grid_room2
        global deviate
        global dia_sign
        
        if state == "GOING_TO_ROOM2":
            dfs(0,0,grid)
            print('afad')
            rotate('left')
            MOTOR_LEFT.set_dps(200)
            MOTOR_RIGHT.set_dps(200)
                
            time.sleep(4) # time it takes to m
            MOTOR_LEFT.set_dps(0)
            MOTOR_RIGHT.set_dps(0)
            state = "IN_ROOM2"
            
        if state == "IN_ROOM2":
            while True:
                if stop_event.is_set():
                    reset_brick()
                    quit()
                print('im in the loop 2')
                dia_sign = -1
                print('scanning')
                scan_for_color()
                
                time.sleep(0.4)
                
                if color == 'green' or deviate:
                    print('b')
                    MOTOR_LEFT.set_dps(200)
                    MOTOR_RIGHT.set_dps(200)
                    time.sleep(1)
                    MOTOR_LEFT.set_dps(0)
                    MOTOR_RIGHT.set_dps(0)
                    time.sleep(0.1)
                    rotate_diagonal()
                    deviate = False
                
                
                #if fire_counter == 0:
                    #break
                
                MOTOR_LEFT.set_dps(-200)
                MOTOR_RIGHT.set_dps(-200)
                
                time.sleep(0.5) # time it takes to move one sticker
                #print('a')
                MOTOR_LEFT.set_dps(0)
                MOTOR_RIGHT.set_dps(0)
                time.sleep(0.5)
            
            break
            state = "RETURN"
            
        if state == "RETURN":
            print("returning\n")
            dfs(3,3,grid_return)
            break
            
def release_sandbag():
    
    
    global fire_counter
    print("Dispensing!")
    MOTOR_SB.set_dps(100)
    time.sleep(2)
    MOTOR_SB.set_power(-12)
    time.sleep(3)
    MOTOR_SB.set_power(0)
    print("Fire put out!")
    fire_counter -= 1
    while color == 'red':
        time.sleep(1)
    print('namir')
        
    if fire_counter <= 0:
        active_fire = False
        sb_thread.stop()
        

def scan_for_color():
    while True:
        check_emergency_stop()
        print('im in the loop 3')
        rotate('right')
        print('right')
        rotate('left', 200)
        print('left')
        
        if deviate:
            dia_sign = 1
            
        rotate('left')
        print('left')
        rotate('right', 200)
        print('right')
        break
        

def dfs(row, col, grid):
    global direction
    
    if grid[row][col] == -2:
        return True
    
    grid[row][col] = 1
    
    print("row:" + str(row) + ' ' +"col:" + str(col)+ ' ' + 'grid'+ str(grid[row][col]))
    adj = get_adjacent(row, col)
    
    for i in range(len(adj)):
        newRow = adj[i][0]
        newCol = adj[i][1]
        
        if grid[newRow][newCol] == -1 or grid[newRow][newCol] == 1:
            continue
        
        update_pos(row, newRow, col, newCol)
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
    

def get_adjacent(row, col):
    global state
    adj = []
    dRow = []
    dCol = []
    
    if state == "IN_ROOM2":
        dRow = [-1, -1, 0, 1, 1]
        dCol = [0, 1, 1, 1, 0]
    else:
        dRow = [0, 1, -1, 0]
        dCol = [1, 0, 0, -1]
    
    for i in range(len(dRow)):
        newRow = row + dRow[i]
        newCol = col + dCol[i]
        
        if cell_exists(newRow, newCol):
            validAdj = []
            validAdj.append(newRow)
            validAdj.append(newCol)
            adj.append(validAdj)
            
    return adj
        

def cell_exists(row, col):
    global grid
    return row >= 0 and row < len(grid) and col >= 0 and col < len(grid[0])
    
    
def rotate(direction, speed = 100):
    global prev_gyro_angle
    global gyro_angle
    global fire_counter
    global deviate
    global dia_sign
    sign = 1
    if direction == 'left':
        sign = -1
    MOTOR_LEFT.set_dps(speed * sign)
    MOTOR_RIGHT.set_dps(-speed * sign)
    
    #time.sleep(10)
    
    while True:
        #print('a')
        #if emergency_stop:
            #break
        
        check_emergency_stop()
            
        
        if color == "red":
            MOTOR_LEFT.set_dps(0)
            MOTOR_RIGHT.set_dps(0)
            #time.sleep(0.5)
            #MOTOR_LEFT.set_dps(speed*-sign)
            #MOTOR_RIGHT.set_dps(-speed*-sign)
            time.sleep(0.2)
            MOTOR_LEFT.set_dps(speed+50)
            MOTOR_RIGHT.set_dps(speed+50)
            time.sleep(0.8)
            MOTOR_LEFT.set_power(0)
            MOTOR_RIGHT.set_power(0)
            release_sandbag()
            time.sleep(2)
        else:
            MOTOR_LEFT.set_dps(speed * sign)
            MOTOR_RIGHT.set_dps(-speed * sign)
            
        if type(gyro_angle) == int:
            global state
            if color == 'green':
                deviate = True 
            if abs(gyro_angle - prev_gyro_angle) >= 60:
                MOTOR_LEFT.set_dps(speed * sign)
                MOTOR_RIGHT.set_dps(-speed * sign)#it was set at set_power but the speed value was 100
                #print("gyro no value?", gyro_angle)
                    
            if abs(gyro_angle - prev_gyro_angle) >= 80:
                MOTOR_LEFT.set_power(8*sign)
                MOTOR_RIGHT.set_power(-8 *sign)
                
            if abs(gyro_angle - prev_gyro_angle) >= 90:
                prev_gyro_angle = gyro_angle
                MOTOR_LEFT.set_power(0)
                MOTOR_RIGHT.set_power(0)
                time.sleep(0.1)
                break
            
def rotate_diagonal():
    global prev_gyro_angle
    global gyro_angle
    global dia_sign
    
    MOTOR_LEFT.set_dps(200 * dia_sign)
    MOTOR_RIGHT.set_dps(-200 * dia_sign)
    
    while True:
        check_emergency_stop()
    
        if gyro_angle is not None:
            global state
            if abs(gyro_angle) >= prev_gyro_angle + 30:
                MOTOR_LEFT.set_power(15 * dia_sign)
                MOTOR_RIGHT.set_power(-15 * dia_sign)
                    
            if abs(gyro_angle) >= prev_gyro_angle + 35:
                MOTOR_LEFT.set_power(8 * dia_sign)
                MOTOR_RIGHT.set_power(-8 * dia_sign)
                
            if abs(gyro_angle) >= prev_gyro_angle + 45:
                prev_gyro_angle = gyro_angle
                MOTOR_LEFT.set_power(0)
                MOTOR_RIGHT.set_power(0)
                time.sleep(1)
                break

def update_pos(row, newRow, col, newCol):
    global distance_from_wall
    global direction
    last_dist = US_SENSOR.get_value()
    print(last_dist)
    
    if direction == 'N':
        if newRow - row == 1:
            rotate('right')
            direction = 'E'
        if newRow - row == -1:
            rotate('left')
            direction = 'W'
                      
    if direction == 'S':
        if newRow - row == -1:
            rotate('right')
            direction = 'W'
        if newRow - row == 1:
            rotate('left')
            direction = 'E'
                        
    if direction == 'E':
        if newCol - col == -1:
            rotate('right')
            direction = 'S'
        if newCol - col == 1:
            rotate('left')
            direction = 'N'
                
        
    if direction == 'W':
        if newCol - col == 1:
            rotate('right')
            direction = 'N'
        if newCol - col == -1:
            rotate('left')
            direction = 'S'
    
    last_dist = US_SENSOR.get_value()
    time.sleep(1)
    while True:
        check_emergency_stop()
        MOTOR_LEFT.set_dps(200)
        MOTOR_RIGHT.set_dps(200)
        
        if distance_from_wall <= last_dist - 20:
            print("A")
            last_dist = distance_from_wall
            MOTOR_LEFT.set_power(0)
            MOTOR_RIGHT.set_power(0)
            time.sleep(0.5)
            break


def check_emergency_stop():
    if stop_event.is_set():
            reset_brick()
            exit()    
        
        
sensor_thread = threading.Thread(target=poll_sensors, daemon=True)
wheel_thread = threading.Thread(target=wheel_movement, daemon=True)


sensor_thread.start()
wheel_thread.start()

try:
    sensor_thread.join()
    wheel_thread.join()
    pass
    print('threads stopped')

except BaseException:
    pass


'''
print("dispensing?")
MOTOR_SB.set_power(20)
print("fuck you")
'''
def hardcode():
    move_to_coordinate(3)
    rotate('right')
    move_to_coordinate(4)
    rotate('left')
    rotate('left')
    move_to_coordinate(5)
    rotate('left')
    move_to_coordinate(5)