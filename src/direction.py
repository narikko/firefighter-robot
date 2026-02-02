

class direction():
    """ Gives the angle between 0 and 359 degrees """
    sign = 1
    def __init__(self, angle = 0):
        if abs(angle / 360) >= 1 or angle < 0:
            self.angle = angle - 360 * (angle // 360)
            if self.angle < 0:
                self.angle += 360
        else:
            self.angle = angle
        
    def add_angle(self, user_input):
        if abs(user_input) > 180:
            raise ValueError('invalid angle, must be between -180 and 180')
        
        if self.angle + user_input >= 360:
            self.angle = self.angle + user_input - 360
        elif self.angle + user_input < 0:
            self.angle = self.angle + user_input + 360
        else:
            self.angle = self.angle + user_input
            
    def set_angle(self, angle):
        if abs(angle / 360) >= 1:
            self.angle = angle - 360 * (angle // 360)
        else:
            self.angle = angle
            
    def is_closest(self, angle2):
        """ returns 1 if cw, -1 if ccw"""
        angle2 = direction()
        if angle2.angle - self.angle < 0:
            return 1  #'cw'
        else:
            return -1  #'ccw'
        
    