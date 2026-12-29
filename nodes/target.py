import sys

import pygame

from nodes.node import Node
from settings import NONE_ICON_PATH


import constants

class Target(Node):
    def __init__(self):
        super().__init__()
        self.velocity = pygame.math.Vector2(0, 0)
        self.speed = 0.0
        self.name: str = "Target"
        self.icon = pygame.image.load(NONE_ICON_PATH)

    def render(self):
        super().render()
        pygame.draw.rect(constants.WINDOW, (255, 0, 0), (self.position.x, self.position.y, 30, 30))

    def update(self):
        pass