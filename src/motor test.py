from utils.brick import EV3ColorSensor, EV3UltrasonicSensor, EV3GyroSensor, Motor, reset_brick, TouchSensor, wait_ready_sensors, time




MOTOR_LEFT = Motor('A')
MOTOR_RIGHT = Motor('B')

MOTOR_LEFT.set_dps(180)
MOTOR_RIGHT.set_dps(180)
while True:
    print(MOTOR_LEFT.get_dps(), MOTOR_RIGHT.get_dps())
