from nodes import Node
import pygame
from custom_types import *

from settings import NODE_ICON_PATH

import constants

class Script(Node):
    def __init__(self):
        super().__init__()
        self.name: str = "Script"
        self.icon: pygame.Surface = pygame.image.load("node_icons/script_icon.png")

    def render(self):
        super().render()

    def update(self):
        super().update()