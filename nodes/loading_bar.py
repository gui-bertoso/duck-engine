import sys
import pygame
from nodes.node import Node
from settings import LOADING_ICON_PATH
from custom_types import *


class LoadingBar(Node):
    def __init__(self):
        super().__init__()
        self.size = Vec2i(10, 10)
        self.max_value: int = 100
        self.value: int = 50
        self.name: str = "LoadingBar"

        self.base_color: Color = Color(50, 50, 50)
        self.fill_color: Color = Color(150, 150, 150)
        self.icon: pygame.Surface  = pygame.image.load(LOADING_ICON_PATH)

    def render(self):
        super().render()
        percentage = self.value / self.max_value
        fill_size = self.size.x * percentage
        pygame.draw.rect(self.window, self.base_color, (self.position.x, self.position.y, self.size.x, self.size.y))
        pygame.draw.rect(self.window, self.fill_color, (self.position.x, self.position.y, fill_size, self.size.y))

    def update(self):
        pass