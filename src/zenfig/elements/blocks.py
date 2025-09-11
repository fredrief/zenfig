import numpy as np
from zenfig.group import Group
from zenfig.elements.compounds import OpenPath
from zenfig.primitives import Path


class Sampler(Group):
    """Sampler element
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def _build(self, *args, **kwargs):
        p1 = OpenPath((10, 0), ostart=False, oend=True, name='p1')
        p2 = OpenPath((10, 0), ostart=True, oend=False, name='p2')
        p2.place(at=p1.end() + (10, 0), anchor=p2.start())

        p_start = (10, 5)
        p_end = p2.start()
        angle = np.degrees(np.arctan2(p_end[1] - p_start[1], p_end[0] - p_start[0]))
        p3 = Path(start=p_start, stop=p2.c0.point(angle + 180), name='p3')
        self.add(p1)
        self.add(p2)
        self.add(p3)


    def __repr__(self):
        return f"Sampler({self.name})"

    def input(self, level=0):
        return self.get_absolute_coords(self.p1.start(), level=level)

    def output(self, level=0):
        return self.get_absolute_coords(self.p2.end(), level=level)

class Quantizer(Group):
    """Quantizer element
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def _build(self, *args, **kwargs):
        steps = 4
        n_path_segments = 2*steps - 1
        path_length = 4
        p = Path(start=(0, 0), stop=(path_length, 0), name='p0')
        self.add(p)
        for i in range(1, n_path_segments):
            start = p.stop()
            if i % 2 == 0:
                end = start + (path_length, 0)
            else:
                end = start + (0, path_length)
            p = Path(start=start, stop=end, name=f'p{i}')
            self.add(p)

        self.add_border(padding=2, square=True)

    def input(self, level=0):
        return self.west(level=level)

    def output(self, level=0):
        return self.east(level=level)
