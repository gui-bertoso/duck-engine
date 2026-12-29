import pygame
from custom_types import *
from nodes import *


import constants

class Rect(Node):
    def __init__(self):
        super().__init__()
        self.resizable: bool = True
        self.size: Vec2i = Vec2i(100, 100)
        self.color: Color = Color(255, 0, 0)
        self.border_color: Color = Color(0, 0, 0)
        self.border_width: int = 3
        self.name: str = "Rect"

        self.l_size: Vec2i = Vec2i(0, 0)
        self.l_pos: Vec2i = Vec2i(0, 0)
        self.l_border_width: int = 0

        self.icon = pygame.image.load("node_icons/rect.png")

        self.rect: pygame.Rect = pygame.rect.Rect(self.position.x, self.position.y, self.size.x, self.size.y)

    def render(self):
        if self.l_size != self.size or self.l_pos != self.position:
            self.l_size = self.size
            self.l_pos = self.position

            self.rect = pygame.rect.Rect(self.position.x, self.position.y, self.size.x, self.size.y)
        pygame.draw.rect(constants.WINDOW, tuple(self.color), self.rect)

        super().render()


    def update(self):
        super().update()
        if self.resizable:
            pass