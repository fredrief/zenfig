from zenfig.element import Element
from zenfig.geometry import Rectangle
from zenfig.primitives import Node


class Group(Element):
    """Group element that can hold and manage child elements.

    A group is a special type of element that can contain other elements
    and manages their collective rendering. It provides hierarchical organization
    of drawing elements with optional geometric shape and border.

    When is_canvas=True, this group acts as the root canvas for a drawing.

    Args:
        picture (Picture, optional): The parent picture object (required for canvas)
        is_canvas (bool, optional): Whether this shape is the root canvas (default: False)
        **kwargs: Additional keyword arguments passed to Element constructor
    """
    def __init__(self, *args, **kwargs):
        super().__init__(**kwargs)
        self.children = []

        self.picture = kwargs.get("picture", None)
        self.is_canvas = kwargs.get("is_canvas", False)

        # We need to build first, then set the origin.
        self._build(*args, **kwargs)

    def __repr__(self):
        """String representation of the Group."""
        name_str = f"'{self.name}' " if self.name else ""
        canvas_str = " [canvas]" if getattr(self, 'is_canvas', False) else ""
        return f"Group {name_str}, {len(self.children)} children{canvas_str}"

    def __getattr__(self, name):
        """Access child elements by their name as attributes.

        Args:
            name (str): The name of the child element to retrieve

        Returns:
            Element: The child element with the matching name

        Raises:
            AttributeError: If no child element with the given name exists
        """
        # Search for a child element with the given name
        for child in self.children:
            if hasattr(child, 'name') and child.name == name:
                return child

        # If no child found, raise AttributeError to maintain normal Python behavior
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")

    def _build(self, *args, **kwargs):
        """ To be implemented by subclasses to build the group of elements.
        """
        return

    def set_color(self, color: str):
        """Set the color of the group.
        """
        for child in self.children:
            if hasattr(child, 'set_color'):
                child.set_color(color)

    @property
    def bbox(self):
        """Bounding box of the circle"""
        if not self.children:
            return Rectangle(0, 0, 0, 0)

        # Get bounding boxes of all children
        child_bboxes = []
        for child in self.children:
            if hasattr(child, 'bbox'):
                bbox = child.bbox.translate(child.origin.x, child.origin.y)
                child_bboxes.append(bbox)

        if not child_bboxes:
            return Rectangle(0, 0, 0, 0)

        # Find the union of all bounding boxes
        min_x = min(bbox.x0 for bbox in child_bboxes)
        min_y = min(bbox.y0 for bbox in child_bboxes)
        max_x = max(bbox.x1 for bbox in child_bboxes)
        max_y = max(bbox.y1 for bbox in child_bboxes)

        return Rectangle(min_x, min_y, max_x, max_y)

    def remove(self, element: "Element"):
        """Remove a child element from this container.
        """
        self.children.remove(element)

    def add(self, *elements: "Element"):
        """Add a child element to this container.

        Args:
            element (Element): The element to add as a child
        """
        for element in elements:
            element.parent = self
            self.children.append(element)

    def insert(self, index: int, element: "Element"):
        """Insert a child element at a given index.
        """
        self.children.insert(index, element)
        element.parent = self

    def add_border(self, padding: float = 0, square: bool = False):
        """Add a border to the group.
        """
        bbox = self.bbox
        border_rect = bbox.buffer(padding, square)
        border_node = Node(border_rect, name='border', draw=True)
        self.add(border_node)

    def multiply(self, border_padding: float = 0, n_copies: int = 3, spacing: float = 4):
        """Make it look like there are multiple copies of the group.

        Args:
            border_padding (float, optional): Padding around the border of the group. Defaults to 0.
            n_copies (int, optional): Number of copies of the group. Defaults to 2.
        """
        bbox = self.bbox
        border_rect = bbox.buffer(border_padding)
        border_rect_list = [border_rect]
        for i in range(1, n_copies):
            border_rect_list.append(border_rect.translate(i*spacing, i*spacing))
        for i, border_rect in enumerate(border_rect_list):
            border_node = Node(border_rect, name=f'm{i}', draw=True, fill='white')
            self.insert(0, border_node)



    def draw(self):
        """Render the container by drawing its border (if enabled) and all child elements.
        """
        # Draw all children
        for element in self.children:
            element.draw()
