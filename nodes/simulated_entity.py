import random

import pygame

from nodes.controller import Controller
from nodes.entity import Entity
from nodes.sprite import Sprite

from settings import SIMULATED_ENTITY_ICON_PATH


import constants

class SimulatedEntity(Entity):
    def __init__(self):
        super().__init__()
        self.sprite: Sprite = Sprite()
        self.name: str = "SimulatedEntity"
        self.target_reference = None
        self.controller = Controller()
        self.controller.parent = self
        self.icon = pygame.image.load(SIMULATED_ENTITY_ICON_PATH)

    def update(self):
        self.controller.update()

    def render(self):
        super().render()
        pygame.draw.circle(constants.WINDOW, (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)), self.position, 30)
