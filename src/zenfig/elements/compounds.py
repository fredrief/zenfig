import numpy as np
from zenfig.group import Group
from zenfig.primitives import Path, Circle
from zenfig.geometry import Point

class OpenPath(Group):
    """OpenPath element
    """

    def __init__(self, stop, start=None, ostart=False, oend=False, circle_radius=1.5, draw_options={}, path_options={}, circle_options={}, **kwargs):
        super().__init__(stop, start, ostart, oend, circle_radius, draw_options, path_options, circle_options, **kwargs)

    def _build(self, stop, start, ostart, oend, circle_radius, draw_options, path_options, circle_options, **kwargs):
        # Store original coordinates and configuration

        if start is None:
            start = Point(0,0)
        start = Point(start)
        stop = Point(stop)
        self.place(at=start)

        # Shift stop to get vector from origin
        stop_shifted = stop - start
        start_shifted = Point(0,0)
        angle = np.degrees(np.arctan2(stop_shifted.y, stop_shifted.x))
        self._ostart = ostart
        self._oend = oend
        self._circle_radius = circle_radius

        path_start = start_shifted
        path_stop = stop_shifted

        if ostart:
            # Path should start from the circle perimeter, not center
            dx = round(circle_radius * np.cos(np.radians(angle)), 2)
            dy = round(circle_radius * np.sin(np.radians(angle)), 2)
            path_start = Point(start_shifted.x + dx, start_shifted.y + dy)

        if oend:
            # Path should end at the circle perimeter, not center
            dx = round(circle_radius * np.cos(np.radians(angle + 180)), 2)
            dy = round(circle_radius * np.sin(np.radians(angle + 180)), 2)
            path_stop = Point(stop_shifted.x + dx, stop_shifted.y + dy)

        # Create path with modified coordinates
        p1 = Path(start=path_start, stop=path_stop, name='p0', draw_options=draw_options, path_options=path_options)
        self.add(p1)

        # Add circles if needed
        if ostart:
            c0 = Circle(start_shifted, circle_radius, name='c0', **circle_options)
            self.add(c0)
        if oend:
            c1 = Circle(stop_shifted, circle_radius, name='c1', **circle_options)
            self.add(c1)


    def __repr__(self):
        """String representation of the OpenPath."""
        s = f"OpenPath {self.name} {self.start()} "
        if self._ostart:
            s += "o"
        s += '-'
        if self._oend:
            s += "o"
        s += f" {self.end()}"
        return s


    def start(self, level=0):
        """Start coordinate - either path start or circle c0 center"""
        if self._ostart:
            return self.get_absolute_coords(self.c0.origin, level=level)
        else:
            return self.get_absolute_coords(self.p0.origin, level=level)

    def end(self, level=0):
        """Stop coordinate - either path stop or circle c1 center"""
        if self._oend:
            return self.get_absolute_coords(self.c1.origin, level=level)
        else:
            return self.get_absolute_coords(self.p0.stop(), level=level)
