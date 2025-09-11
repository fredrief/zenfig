"""Geometry module providing enhanced wrappers around Shapely geometry classes.

This module provides wrapper classes that extend Shapely's geometry classes with
additional functionality useful for drawing and figure creation.
"""

from abc import ABC, abstractmethod
from shapely.geometry import Point as ShapelyPoint
from shapely.geometry import LineString as ShapelyLineString
from shapely.geometry import Polygon as ShapelyPolygon
from shapely.geometry import box
from shapely.affinity import translate, rotate, scale
from typing import Union, Tuple, List, Any
import numpy as np


class Geometry(ABC):
    """Abstract base class for all geometry objects.

    Provides common functionality for transformation operations and property access.
    """

    @property
    @abstractmethod
    def shapely(self) -> Any:
        """Access to the underlying Shapely geometry object."""
        ...

    @property
    def bounds(self) -> Tuple[float, float, float, float]:
        """Bounding box of the geometry as (minx, miny, maxx, maxy)."""
        return self.shapely.bounds


class Point(Geometry):
    """Enhanced wrapper around shapely.Point with additional functionality.

    Provides arithmetic operations and enhanced methods for point manipulation.
    """

    def __init__(self, x: float, y: float = None):
        """Initialize a Point.

        Args:
            x: X-coordinate, or a tuple/list of (x, y) coordinates
            y: Y-coordinate (required if x is not a tuple/list)
        """
        if y is None:
            if isinstance(x, (tuple, list)) and len(x) == 2:
                self._point = ShapelyPoint(x[0], x[1])
            elif hasattr(x, 'x') and hasattr(x, 'y'):
                self._point = ShapelyPoint(x.x, x.y)
            else:
                raise ValueError("If y is None, x must be a tuple/list of coordinates or a point-like object")
        else:
            self._point = ShapelyPoint(x, y)

    @property
    def x(self) -> float:
        """X-coordinate of the point."""
        return self._point.x

    @property
    def y(self) -> float:
        """Y-coordinate of the point."""
        return self._point.y

    @property
    def coords(self) -> Tuple[float, float]:
        """Coordinates as a tuple (x, y)."""
        return (self.x, self.y)

    @property
    def shapely(self) -> ShapelyPoint:
        """Access to the underlying Shapely Point object."""
        return self._point

    def __getitem__(self, index: int) -> float:
        """Get coordinate by index (0 for x, 1 for y)."""
        if index == 0:
            return self.x
        elif index == 1:
            return self.y
        else:
            raise IndexError("Point index out of range (expected 0 or 1)")

    def __add__(self, other: Union['Point', Tuple[float, float], List[float]]) -> 'Point':
        """Add another point or coordinate pair to this point."""
        if isinstance(other, Point):
            return Point(self.x + other.x, self.y + other.y)
        elif isinstance(other, (tuple, list)) and len(other) == 2:
            return Point(self.x + other[0], self.y + other[1])
        elif isinstance(other, (int, float)):
            return Point(self.x + other, self.y + other)
        else:
            raise TypeError(f"Cannot add {type(other)} to Point")

    def __sub__(self, other: Union['Point', Tuple[float, float], List[float]]) -> 'Point':
        """Subtract another point or coordinate pair from this point."""
        if isinstance(other, Point):
            return Point(self.x - other.x, self.y - other.y)
        elif isinstance(other, (tuple, list, np.ndarray)) and len(other) == 2:
            return Point(self.x - other[0], self.y - other[1])
        elif isinstance(other, (int, float)):
            return Point(self.x - other, self.y - other)
        else:
            raise TypeError(f"Cannot subtract {type(other)} from Point")

    def __mul__(self, scalar: float) -> 'Point':
        """Multiply point coordinates by a scalar."""
        if isinstance(scalar, (int, float)):
            return Point(self.x * scalar, self.y * scalar)
        else:
            raise TypeError(f"Cannot multiply Point by {type(scalar)}")

    def __rmul__(self, scalar: float) -> 'Point':
        """Right multiplication (scalar * point)."""
        return self.__mul__(scalar)

    def __truediv__(self, scalar: float) -> 'Point':
        """Divide point coordinates by a scalar."""
        if isinstance(scalar, (int, float)):
            if scalar == 0:
                raise ZeroDivisionError("Cannot divide Point by zero")
            return Point(self.x / scalar, self.y / scalar)
        else:
            raise TypeError(f"Cannot divide Point by {type(scalar)}")

    def __eq__(self, other) -> bool:
        """Check equality with another point."""
        if isinstance(other, Point):
            return self._point.equals(other._point)
        return False

    def __repr__(self) -> str:
        """String representation of the point."""
        return f"Point({self.x}, {self.y})"

    def distance(self, other: 'Point') -> float:
        """Calculate distance to another point."""
        return self._point.distance(other._point)

    def translate(self, dx: float, dy: float) -> 'Point':
        """Return a new point translated by (dx, dy)."""
        return Point(self.x + dx, self.y + dy)

    def rotate(self, angle: float, origin: Union['Point', Tuple[float, float]] = None) -> 'Point':
        """Return a new point rotated by angle (in degrees) around origin.

        Args:
            angle: Rotation angle in degrees
            origin: Point to rotate around (default: (0, 0))
        """
        if origin is None:
            origin = 'center'
        elif isinstance(origin, Point):
            origin = origin.coords

        rotated = rotate(self._point, angle, origin=origin)
        return Point(rotated.x, rotated.y)

class LineString(Geometry):
    """Enhanced wrapper around shapely.LineString with additional functionality."""

    def __init__(self, coordinates: List[Union[Point, Tuple[float, float]]]):
        """Initialize a LineString.

        Args:
            coordinates: List of points or coordinate tuples
        """
        coords = []
        for coord in coordinates:
            if isinstance(coord, Point):
                coords.append(coord.coords)
            elif isinstance(coord, (tuple, list)) and len(coord) == 2:
                coords.append(coord)
            else:
                raise ValueError(f"Invalid coordinate: {coord}")

        self._linestring = ShapelyLineString(coords)

    @property
    def shapely(self) -> ShapelyLineString:
        """Access to the underlying Shapely LineString object."""
        return self._linestring

    @property
    def coords(self) -> List[Tuple[float, float]]:
        """List of coordinate tuples."""
        return list(self._linestring.coords)

    @property
    def points(self) -> List[Point]:
        """List of Point objects."""
        return [Point(x, y) for x, y in self.coords]

    @property
    def length(self) -> float:
        """Length of the linestring."""
        return self._linestring.length

    def __repr__(self) -> str:
        """String representation of the linestring."""
        return f"LineString({len(self.coords)} points, length={self.length:.2f})"

    def translate(self, dx: float, dy: float) -> 'LineString':
        """Return a new linestring translated by (dx, dy)."""
        translated = translate(self._linestring, xoff=dx, yoff=dy)
        return LineString([(x, y) for x, y in translated.coords])

    def rotate(self, angle: float, origin: Union[Point, Tuple[float, float]] = None) -> 'LineString':
        """Return a new linestring rotated by angle (in degrees) around origin."""
        if origin is None:
            origin = 'center'
        elif isinstance(origin, Point):
            origin = origin.coords

        rotated = rotate(self._linestring, angle, origin=origin)
        return LineString([(x, y) for x, y in rotated.coords])

class Circle(Geometry):
    """Circle class for zenfig."""

    def __init__(self, center: Point, radius: float):
        """Initialize a Circle."""
        self._center_point = center
        self._radius = radius
        self._circle = self._center_point.shapely.buffer(radius)

    @property
    def shapely(self) -> ShapelyPolygon:
        """Access to the underlying Shapely Circle object."""
        return self._circle

    @property
    def center(self) -> Point:
        """Center point of the circle."""
        return self._center_point

    @property
    def radius(self) -> float:
        """Radius of the circle."""
        return self._radius

    def translate(self, dx: float, dy: float) -> 'Circle':
        """Return a new circle translated by (dx, dy)."""
        return Circle(self._center_point.translate(dx, dy), self._radius)

class Rectangle(Geometry):
    """Rectangle class for zenfig."""

    def __init__(self, x0: float, y0: float, x1: float, y1: float):
        """Initialize a Rectangle.

        Args:
            x0: X-coordinate of bottom-left corner
            y0: Y-coordinate of bottom-left corner
            x1: X-coordinate of top-right corner
            y1: Y-coordinate of top-right corner
        """
        self._polygon = box(x0, y0, x1, y1)

    @property
    def shapely(self) -> ShapelyPolygon:
        """Access to the underlying Shapely Polygon object."""
        return self._polygon

    @property
    def x0(self) -> float:
        """X-coordinate of bottom-left corner."""
        return self.bounds[0]

    @property
    def y0(self) -> float:
        """Y-coordinate of bottom-left corner."""
        return self.bounds[1]

    @property
    def x1(self) -> float:
        """X-coordinate of top-right corner."""
        return self.bounds[2]

    @property
    def y1(self) -> float:
        """Y-coordinate of top-right corner."""
        return self.bounds[3]

    @property
    def w(self) -> float:
        """Width of the rectangle."""
        return self.x1 - self.x0

    @property
    def h(self) -> float:
        """Height of the rectangle."""
        return self.y1 - self.y0

    @property
    def center(self) -> Point:
        """Center point of the rectangle."""
        return Point((self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2)

    def __repr__(self) -> str:
        """String representation of the rectangle."""
        return f"Rectangle({self.bounds})"

    def buffer(self, padding: float, square: bool = False) -> 'Rectangle':
        """Return a new rectangle with a buffer of padding."""
        buffered = self._polygon.buffer(padding)
        buffered_rect = Rectangle(*buffered.bounds)
        if square:
            w = h = max(buffered_rect.w, buffered_rect.h)
            buffered_rect = Rectangle(buffered_rect.center.x - w/2, buffered_rect.center.y - h/2, buffered_rect.center.x + w/2, buffered_rect.center.y + h/2)
        return buffered_rect

    def translate(self, dx: float, dy: float) -> 'Rectangle':
        """Return a new rectangle translated by (dx, dy)."""
        translated = translate(self._polygon, xoff=dx, yoff=dy)
        return Rectangle(*translated.bounds)

    def rotate(self, angle: float, origin: Union[Point, Tuple[float, float]] = None) -> 'Rectangle':
        """Return a new rectangle rotated by angle (in degrees) around origin."""
        if origin is None:
            origin = 'center'
        elif isinstance(origin, Point):
            origin = origin.coords

        rotated = rotate(self._polygon, angle, origin=origin)
        return Rectangle(*rotated.bounds)

    def union(self, other: 'Rectangle') -> 'Rectangle':
        """Return the union of two rectangles."""
        union = self._polygon.union(other._polygon)
        return Rectangle(*union.bounds)
