#!/usr/bin/env python3

"""
Module to play sounds when the touch sensor is pressed.
This file must be run on the robot.
"""
 
from utils import sound
from utils.brick import TouchSensor, wait_ready_sensors,reset_brick

siren = sound.Sound(duration = 2, pitch="B4", volume=70, mod_f = 0.5, mod_k = 500, cutoff = 1)
TOUCH_SENSOR_1 = TouchSensor(1)

active_fire = True

wait_ready_sensors() # Note: Touch sensors actually have no initialization time


def play_siren():
    """Play a single note."""

    
    siren.repeat_sound(60, 0)
    siren.play()


if __name__=='__main__':
    play_siren()

