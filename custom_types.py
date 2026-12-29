class Vec2:
    def __init__(self, x:float|int=0, y:float|int=0):
        self.x = x
        self.y = y
    def __str__(self) -> str:
        return f"Vec2({self.x},{self.y})"

class Vec2i:
    def __init__(self, x:int=0, y:int=0):
        self.x = x
        self.y = y
    def __str__(self) -> str:
        return f"Vec2i({self.x},{self.y})"
    def __add__(self, other: "Vec2i") -> "Vec2i":
        return Vec2i(self.x + other.x, self.y + other.y)
    def __iter__(self):
        return iter((self.x, self.y))

class Vec2f:
    def __init__(self, x:float=0.0, y:float=0.0):
        self.x = x
        self.y = y
    def __str__(self) -> str:
        return f"Vec2f({self.x},{self.y})"

class Color:
    def __init__(self, r: int=0, g: int=0, b: int=0):
        self.r = r
        self.g = g
        self.b = b
    def __str__(self) -> str:
        return f"Color({self.r},{self.g},{self.b})"
    def __iter__(self):
        return iter((self.r, self.g, self.b))