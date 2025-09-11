from zenfig.group import Group
import tikz as pytikz
from pathlib import Path

class Picture:
    """Picture manager for creating Tikz pictures.

    Args:
        path (str): Full path where the figure will be saved

    """
    def __init__(self, path: str, **kwargs):
        self.path = Path(path)
        self.fig_dir = self.path.parent
        self.name = self.path.name
        self.pic = pytikz.Picture()

        # Create root canvas with drawing reference
        self.canvas = Group(name="canvas", picture=self, is_canvas=True, **kwargs)

        style = kwargs.get('style', 'default')
        if style == 'default':
            self.default_style()

    def __repr__(self):
        """String representation of the Picture."""
        return f"Picture ('{self.name}', {len(self.canvas.children)} elements)"

    def _repr_mimebundle_(self, include, exclude, **kwargs):
        return self.pic._repr_mimebundle_(include, exclude, **kwargs)

    def style(self, *args, **kwargs):
        self.pic.style(*args, **kwargs)

    def default_style(self):
        self.pic.usetikzlibrary('arrows.meta')
        # self.style('every path', thick=True)
        self.style('every path', line_width='0.8pt')
        self.style('Arrow', opt='-{Latex[width=1.5mm, length=1.4mm]}')
        self.style('BackArrow', opt='{Latex[width=1.5mm, length=1.4mm]}-')
        default_tikzset = {
            'x': '1pt',
            'y': '1pt',
        }
        self.pic.tikzset(**default_tikzset)
        self.set_default_colors()

    def set_default_colors(self):
        self.set_color('blue', 'blue!80!black')
        self.set_color('red', 'red!70!black')
        self.set_color('green', 'green!50!black')
        self.set_color('gray', 'gray!50!black')
        self.set_color('orange', 'orange!90!black')
        self.set_color('violet', 'violet!75!black')
        self.set_color('cyan', 'cyan!65!black')
        self.set_color('yellow', 'yellow!85!black')

    def set_color(self, name: str, value: str):
        self.pic.colorlet(name, value)


    def write_image(self, dpi=None):
        # Get the directory from the path
        png_path = self.path.with_suffix('.png')
        self.pic.write_image(png_path, dpi)

    def code(self):
        return self.pic.code()

    def draw(self):
        """Render the drawing by creating Tikz picture and drawing all canvas elements."""
        # Draw all canvas children
        self.canvas.draw()

    def save(self):
        """Save the Tikz picture to the specified file path."""
        with open(self.path, "w") as f:
            f.write(self.pic.code())
