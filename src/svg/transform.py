from abc import ABC, abstractmethod

from svg.point import Point
from math import sin, cos, radians


class Transform(ABC):
    """Represents an atomic svg transformation - a translation, rotation or scaling"""

    @abstractmethod
    def text(self):
        pass

    @abstractmethod
    def transform(self, point):
        pass

    @abstractmethod
    def untransform_vector(self, vector):
        """Undo this transformation's effect on a direction (a difference between points)."""


class Translation(Transform):
    def __init__(self, vector):
        self.vector = vector

    def text(self):
        return 'translate(%f,%f)' % (self.vector.cartesian_coordinates())

    def transform(self, point):
        return point + self.vector

    def untransform_vector(self, vector):
        return vector  # moving doesn't change a direction


class Rotation(Transform):
    def __init__(self, angle, origin=Point(0, 0)):
        self.angle = angle
        self.origin = origin

    def text(self):
        return 'rotate(%f,%f,%f)' % (self.angle, self.origin.x, self.origin.y)

    def transform(self, point):
        # rotate about self.origin, as SVG's rotate(angle, cx, cy) does
        p = point - self.origin
        s = sin(radians(-self.angle))
        c = cos(radians(-self.angle))
        return Point(c*p.x + s * p.y, (c*p.y - s*p.x)) + self.origin

    def untransform_vector(self, vector):
        return Rotation(-self.angle).transform(vector)  # turn back; the origin doesn't matter
