from math import sqrt
from time import sleep
from utils.brick import TouchSensor, wait_ready_sensors, EV3ColorSensor

colors_dict = {
    'red': [219, 33, 18],
    'green': [180, 280, 35],
    #'blue': [30, 72, 75],
    'yellow': [350, 293, 36],
    'black': [15, 18, 10],
    #'orange': [300, 80, 50],
    'purple': [112, 63, 69],
    'white': [400, 450, 250]}

normalized_colors_dict = {
    'red': [0.795, 0.131, 0.0738],
    'green': [0.340, 0.575, 0.0851],
    #'blue': [0.169, 0.407, 0.434],
    'yellow': [0.506, 0.438, 0.0555],
    'black': [0.370, 0.426, 0.204],
    'orange': [0.698, 0.186, 0.116],
    'purple': [0.459, 0.258, 0.283],
    'white': [0.364, 0.409, 0.227]}

#if __name__ == '__main__':
TOUCH_SENSOR = TouchSensor(2)
#print('1')
color_SENSOR = EV3ColorSensor(3)
#print(2)
wait_ready_sensors()
#print(3)

def get_color_distance(color, reference_color):
    """
    list, list --> float
    """
    distance = sqrt((abs(color[0] - reference_color[0]) ** 2) \
                    + (abs(color[1] - reference_color[1]) ** 2) \
                    + (abs(color[2] - reference_color[2])) ** 2)
    return distance
    
def get_color():

    cs_rgb = None

    while cs_rgb == None or cs_rgb == [0, 0, 0] or cs_rgb == [None, None, None]:
        cs_rgb = color_SENSOR.get_rgb()
        #print('trying')

    
    smallest_distance = 10000.0 
    for color_name, color in colors_dict.items():
        distance = get_color_distance(cs_rgb, color)
        
        if distance < smallest_distance:
            smallest_distance = distance
            closest_color = color_name
    print(cs_rgb, closest_color)
    return closest_color

def normalize_color(rgb_value):
    normalized_color = []
    total_rgb = sum(rgb_value)
    for color in rgb_value:
        normalized_component = color / total_rgb
        normalized_color.append(normalized_component)
    return normalized_color


def get_normalized_color():
    cs_rgb = None

    while cs_rgb == None or cs_rgb == [0, 0, 0] or cs_rgb == [None, None, None]:
        cs_rgb = color_SENSOR.get_rgb()
        for component in cs_rgb:
            if component == 0:
                cs_rbg = None
        #print('trying')

    
    smallest_distance = 10000.0 
    for color_name, color in normalized_colors_dict.items():
        normalized_rgb = normalize_color(cs_rgb)
        #print(normalized_rgb)
        distance = get_color_distance(normalized_rgb, color)
        
        if distance < smallest_distance:
            smallest_distance = distance
            closest_color = color_name
    
        
    #print('AAAAAAAAAAUUUUUUUUUUUUUUUUUUUUUUUGGGGGGGGGGGGGGGHHHHHHHHHHHHHHHHHHHHHH')
    if closest_color == 'green' and sum(cs_rgb) < 400:
        closest_color = 'black'
        #print('overwrite')
    if closest_color == 'green':
        print(cs_rgb)
    #print(cs_rgb, normalized_rgb, closest_color)
    return closest_color

if __name__ == '__main__':
    pass
    #color_SENSOR.set_mode('component')
    #print('setting mode')
    #while True:
        #if TOUCH_SENSOR.is_pressed():
            #print(get_normalized_color())
            #sleep(0.5)
    
