import random
import pygame
from custom_types import *

from settings import EMPTY_NODE_ICON_PATH


class EmptyNode:
    def __init__(self):
        self.id: int = random.randint(0, 99999999999999)
        self.name: str = ""
        self.icon: pygame.Surface = pygame.image.load(EMPTY_NODE_ICON_PATH)
