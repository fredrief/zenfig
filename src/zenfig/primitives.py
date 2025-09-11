from tikz import circle, topath
import numpy as np
from zenfig.element import Element
from zenfig.geometry import Rectangle, Point, LineString
from zenfig.geometry import Circle as GeometryCircle

class Node(Element):
    """Node element for drawing nodes.
    """

    def __init__(self, *args, name=None, text=None, **kwargs):
        super().__init__(name=name, **kwargs)
        self._set_geometry(*args)

        self.name = name
        self.text = text
        default_options = {
            "inner_sep": "2pt",
            "outer_sep": "0pt",
            "anchor": "south west",
        }
        self.node_options = {**default_options, **kwargs}

    def __repr__(self):
        """String representation of the Node."""
        name_str = f"'{self.name}' " if self.name else ""
        return f"Node {name_str}({self.bbox})"

    def _set_geometry(self, *args):
        if len(args) == 0:
            x0, y0 = 0, 0
            x1, y1 = 0, 0
        elif len(args) == 1 and isinstance(args[0], Rectangle):
            rect = args[0]
            x0, y0 = rect.x0, rect.y0
            x1, y1 = rect.x1, rect.y1
        elif len(args) == 2:
            c0, c1 = args
            x0, y0 = c0
            x1, y1 = c1
        elif len(args) == 3:
            origin, w, h = args
            x0, y0 = origin
            x1, y1 = x0 + w, y0 + h
        elif len(args) == 4:
            x0, y0, x1, y1 = args
        else:
            raise ValueError(
                "Node() takes either:\n"
                "  - 0 arguments: (x0, y0, x1, y1) = (0, 0, 0, 0)\n"
                "  - 1 arguments: (x0, y0)\n"
                "  - 2 arguments: x0, y0, x1, y1\n"
                "  - 3 arguments: origin, width, height\n"
                "  - 4 arguments: x0, y0, x1, y1 (opposite corners)"
            )
        self.origin = Point(x0, y0)
        # The bounding box of a node should always have lower left corner at the origin
        self.geometry = Rectangle(0, 0, x1 - x0, y1 - y0)

    def estimate_geometry_from_text(self):
        """Estimate the size of the node based on the text.
        """
        if not self.text:
            return 0, 0

        # Default font size in TikZ is approximately 10pt
        # Character width is roughly 0.6 * font_size
        # Character height is roughly 1.2 * font_size
        font_size = 8  # pt
        char_width = 0.6 * font_size
        char_height = 1.2 * font_size

        # Estimate text dimensions
        text_width = len(self.text) * char_width
        text_height = char_height

        # Add inner sep (default is 2pt on each side)
        inner_sep = 2  # pt
        total_width = text_width + 2 * inner_sep
        total_height = text_height + 2 * inner_sep

        self.geometry = Rectangle(0, 0, total_width, total_height)


    def draw(self):
        """Draw the rectangle to the SVG drawing.

        Renders the rectangle using the drawing's SVG object with the
        current position, dimensions from geometry, and style settings.
        """
        picture = self.get_pic()
        node_options = self.node_options.copy()
        if self.color:
            node_options[self.color] = True
        if picture and hasattr(picture, 'pic'):
            x, y = self.origin_abs().x, self.origin_abs().y
            w, h = self.geometry.w, self.geometry.h
            text = self.text if self.text else ''
            name = self.name if self.name else ''
            picture.pic.node(text, name=name, at=(x, y), minimum_width=f'{w}pt', minimum_height=f'{h}pt', **node_options)


class Path(Element):
    """Path element for drawing paths.
    """

    def __init__(self, **kwargs):
        name = kwargs.get('name', None)
        super().__init__(name=name)
        if 'start' in kwargs:
            start = kwargs.get('start')
        else:
            start = (0, 0)
        if 'stop' in kwargs:
            stop = kwargs.get('stop')
        elif 'angle' in kwargs and 'length' in kwargs:
            angle = kwargs.get('angle')
            length = kwargs.get('length')
            stop = (start[0] + length * np.cos(np.radians(angle)), start[1] + length * np.sin(np.radians(angle)))
        else:
            raise ValueError("Path() takes either:\n"
                             "  - 2 arguments: start, stop\n"
                             "  - 1 argument: angle, length")

        self.geometry = LineString([Point(0,0), Point(stop) - Point(start)])
        self.origin = Point(start)

        draw_options = kwargs.get('draw_options', {})
        path_options = kwargs.get('path_options', {})
        default_draw_options = {}
        default_path_options = {}

        self.draw_options = {**default_draw_options, **draw_options}
        self.path_options = {**default_path_options, **path_options}

    def __repr__(self):
        """String representation of the Path."""
        name_str = f"'{self.name}' " if self.name else ""
        return f"Path {name_str}({self.origin}, {self.stop()})"

    def start(self, level=0):
        """Start point of the path"""
        return self.get_absolute_coords(self.geometry.points[0], level=level)

    def stop(self, level=0):
        """Stop point of the path"""
        return self.get_absolute_coords(self.geometry.points[1], level=level)

    def mid(self, level=0):
        """Mid point of the path"""
        return self.get_absolute_coords((self.geometry.points[0] + self.geometry.points[1]) / 2, level=level)

    @property
    def angle(self):
        """Angle of the path in degrees"""
        dx = self.stop().x - self.start().x
        dy = self.stop().y - self.start().y
        return np.degrees(np.arctan2(dy, dx))

    @property
    def length(self):
        """Length of the path"""
        return self.geometry.length

    @property
    def line_width(self):
        s = self.draw_options.get('line_width', '0.8pt')
        # Extract numeric value and convert to float
        if s.endswith('pt'):
            return float(s[:-2])
        else:
            raise ValueError(f"Invalid width: {s}")

    def draw(self):
        """Draw the path to the SVG drawing.
        """
        picture = self.get_pic()
        draw_options = self.draw_options.copy()
        if self.color:
            draw_options[self.color] = True
        if picture and hasattr(picture, 'pic'):
            stop = self.geometry.points[1]
            stop_abs = self.get_absolute_coords(stop)
            start_abs = self.origin_abs()
            extend_length = self.line_width / 2
            angle = self.angle
            extended_start_x = start_abs.x + extend_length * np.cos(np.radians(angle))
            extended_start_y = start_abs.y + extend_length * np.sin(np.radians(angle))
            extended_stop_x = stop_abs.x + extend_length * np.cos(np.radians(angle))
            extended_stop_y = stop_abs.y + extend_length * np.sin(np.radians(angle))
            extended_start = Point(extended_start_x, extended_start_y)
            extended_stop = Point(extended_stop_x, extended_stop_y)
            picture.pic.draw((extended_start.x, extended_start.y), topath((extended_stop.x, extended_stop.y), **self.path_options), **draw_options)


class Circle(Element):
    """Circle element for drawing circles.
    """

    def __init__(self, position, radius, anchor='center', name=None, draw_options=None, circle_options=None):
        super().__init__(name=name)
        self.geometry = GeometryCircle(Point(0,0), radius)
        self.origin = Point(0, 0)  # Initialize origin
        self.place(position, anchor)

        self.draw_options = draw_options or {}
        self.circle_options = circle_options or {}

    def __repr__(self):
        """String representation of the Circle."""
        name_str = f"'{self.name}' " if self.name else ""
        return f"Circle {name_str}(({self.origin.x}, {self.origin.y}), r={self.radius})"


    @property
    def radius(self):
        """Radius of the circle"""
        return self.geometry.radius

    def place(self, position, anchor='center'):
        """Place the circle at the given position.
        The origin is the center of the circle.
        Anchor might be 'center' or a numeric angle in degrees.
        """
        # Ensure position is a Point
        if not isinstance(position, Point):
            position = Point(position)

        if anchor == "center":
            self.origin = position
        elif isinstance(anchor, (int, float)):
            dx = self.radius * np.cos(np.radians(anchor))
            dy = self.radius * np.sin(np.radians(anchor))
            self.origin = position + Point(dx, dy)
        else:
            raise ValueError(f"Invalid anchor: {anchor}. Must be 'center' or a numeric angle in degrees.")

    def point(self, angle):
        """Get the point on the circle at the given angle.
        Returns the point in the parent's coordinate system.
        """
        if isinstance(angle, (int, float)):
            dx = self.radius * np.cos(np.radians(angle))
            dy = self.radius * np.sin(np.radians(angle))
            return self.origin_abs().x + dx, self.origin_abs().y + dy
        else:
            raise ValueError(f"Invalid angle: {angle}")


    def draw(self):
        """Draw the circle to the SVG drawing.
        """
        picture = self.get_pic()
        if picture and hasattr(picture, 'pic'):
            draw_options = self.draw_options.copy()
            if self.color:
                draw_options[self.color] = True
            xc, yc = self.origin_abs().x, self.origin_abs().y
            r = self.radius
            picture.pic.draw((xc, yc), circle(r, **self.circle_options), **draw_options)

