from zenfig.geometry import Rectangle, Point
from typing import Tuple

class Element:
    """Base class for all drawable elements in a figure.

    This abstract class provides the common interface and properties for all
    elements that can be added to a drawing. All specific element types should
    inherit from this class.

    Args:
        **kwargs: Additional keyword arguments including:
            - x0 (int): Starting x-coordinate relative to parent (default: 0)
            - y0 (int): Starting y-coordinate relative to parent (default: 0)
    """
    def __init__(self, **kwargs):
        self.parent = None
        self.name = kwargs.get('name', None)
        # Initialize origin
        # The origin gives the position of self in parents coordinate system
        self.origin = Point(0, 0)
        self.geometry = None
        self.color = None

    def __repr__(self):
        """String representation of the Element."""
        name_str = f"'{self.name}' " if self.name else ""
        return f"Element {name_str}"

    def origin_abs(self, level=None):
        """Get the absolute coordinates of the origin."""
        return self.get_absolute_coords(Point(0,0), level=level)

    @property
    def bbox(self):
        """Bounding box of the circle"""
        return Rectangle(*self.geometry.bounds)

    # Directional coordinate properties
    # These are returned in parent's coordinate system based on bbox coordinates
    def center(self, level=0):
        """Center coordinate (center of the bounding box)"""
        bbox = self.bbox
        center_x = bbox.x0 + bbox.w / 2
        center_y = bbox.y0 + bbox.h / 2
        return self.get_absolute_coords(Point(center_x, center_y), level=level)

    def north(self, level=0):
        """North coordinate (center top of bounding box)"""
        bbox = self.bbox
        center_x = bbox.x0 + bbox.w / 2
        north_y = bbox.y1
        return self.get_absolute_coords(Point(center_x, north_y), level=level)

    def south(self, level=0):
        """South coordinate (center bottom of bounding box)"""
        bbox = self.bbox
        center_x = bbox.x0 + bbox.w / 2
        south_y = bbox.y0
        return self.get_absolute_coords(Point(center_x, south_y), level=level)

    def east(self, level=0):
        """East coordinate (center right of bounding box)"""
        bbox = self.bbox
        east_x = bbox.x1
        center_y = bbox.y0 + bbox.h / 2
        return self.get_absolute_coords(Point(east_x, center_y), level=level)

    def west(self, level=0):
        """West coordinate (center left of bounding box)"""
        bbox = self.bbox
        west_x = bbox.x0
        center_y = bbox.y0 + bbox.h / 2
        return self.get_absolute_coords(Point(west_x, center_y), level=level)

    def north_east(self, level=0):
        """North-east coordinate (top right corner of bounding box)"""
        bbox = self.bbox
        return self.get_absolute_coords(Point(bbox.x1, bbox.y1), level=level)

    def north_west(self, level=0):
        """North-west coordinate (top left corner of bounding box)"""
        bbox = self.bbox
        return self.get_absolute_coords(Point(bbox.x0, bbox.y1), level=level)

    def south_east(self, level=0):
        """South-east coordinate (bottom right corner of bounding box)"""
        bbox = self.bbox
        return self.get_absolute_coords(Point(bbox.x1, bbox.y0), level=level)

    def south_west(self, level=0):
        """South-west coordinate (bottom left corner of bounding box)"""
        bbox = self.bbox
        return self.get_absolute_coords(Point(bbox.x0, bbox.y0), level=level)

    def translate(self, dx: float, dy: float):
        """Translate the element by (dx, dy)."""
        self.origin = self.origin + Point(dx, dy)

    def get_absolute_coords(self, p: Point, level: int = None):
        """Get the absolute coordinates of a point by recursively adding parent positions."""
        p_abs = p + self.origin
        if self.parent is None or level == 0:
            return p_abs
        if level is None:
            return self.parent.get_absolute_coords(p_abs)
        return self.parent.get_absolute_coords(p_abs, level - 1)

    def set_color(self, color: str):
        """Set the color of the element.
        """
        self.color = color


    def place(self, at: Tuple[float, float], anchor='origin'):
        """Place the anchor of the element at the given position.
        """

        if isinstance(anchor, (tuple, list, Point)):
            anchor = Point(anchor)
            current_pos = anchor
        elif anchor == 'origin':
            current_pos = self.origin
        elif anchor == 'center':
            current_pos = self.center()
        elif anchor == 'north':
            current_pos = self.north()
        elif anchor == 'south':
            current_pos = self.south()
        elif anchor == 'east':
            current_pos = self.east()
        elif anchor == 'west':
            current_pos = self.west()
        elif anchor == 'north_east':
            current_pos = self.north_east()
        elif anchor == 'north_west':
            current_pos = self.north_west()
        elif anchor == 'south_east':
            current_pos = self.south_east()
        elif anchor == 'south_west':
            current_pos = self.south_west()
        else:
            raise ValueError(f"Invalid anchor: {anchor}")

        dx = at[0] - current_pos.x
        dy = at[1] - current_pos.y
        self.translate(dx, dy)


    def get_canvas(self):
        """Get the root canvas by traversing up the parent hierarchy.

        Returns:
            Group: The root canvas element (Group with is_canvas=True)
        """
        if hasattr(self, 'is_canvas') and getattr(self, 'is_canvas', False):
            return self
        if self.parent is None:
            return None
        return self.parent.get_canvas()

    def get_pic(self):
        """Get the root picture by traversing up to the canvas and then to its picture.

        Returns:
            Picture: The root picture object
        """
        canvas = self.get_canvas()
        return canvas.picture if canvas else None

    def draw(self):
        """Abstract method for rendering the element.

        This method should be implemented by all subclasses to define
        how the specific element type should be drawn.

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement the draw method")



