import math
from pygame import Rect

class Helper:
    @staticmethod
    def clamp(val:float, low:float, high:float):
        return max(low, min(val, high))

    @staticmethod
    def remap(val:float, min1:float, max1:float, min2:float, max2:float):
        return min2 + (float(val - min1) / float(max1 - min1) * (max2 - min2))

    @staticmethod
    def lerp(pos:float, low:float, high:float):
        return (1 - pos) * low + pos * high

    @staticmethod
    def rotate_point(point:tuple[float,float], origin:tuple[float,float], angleRad:float):
        return (
            origin[0] + (point[0]-origin[0]) * math.cos(angleRad) - (point[1]-origin[1]) * math.sin(angleRad),
            origin[1] + (point[0]-origin[0]) * math.sin(angleRad) + (point[1]-origin[1]) * math.cos(angleRad)
        )

    @staticmethod
    def rotate_rect(rect:Rect, rotationDeg:float):
        center = rect.center

        rotationRad = math.radians(rotationDeg)

        ret_rect = []

        ret_rect.append(Helper.rotate_point(rect.topleft, center, rotationRad))
        ret_rect.append(Helper.rotate_point(rect.topright, center, rotationRad))
        ret_rect.append(Helper.rotate_point(rect.bottomleft, center, rotationRad))
        ret_rect.append(Helper.rotate_point(rect.bottomright, center, rotationRad))

        return ret_rect