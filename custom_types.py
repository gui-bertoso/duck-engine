class Vec2:
    def __init__(self, x:float|int=0, y:float|int=0):
        self.x = x
        self.y = y

class Vec2i:
    def __init__(self, x:int=0, y:int=0):
        self.x = x
        self.y = y

class Vec2f:
    def __init__(self, x:float=0.0, y:float=0.0):
        self.x = x
        self.y = y

class Color:
    def __init__(self, r: int=0, g: int=0, b: int=0):
        self.r = r
        self.g = g
        self.b = b