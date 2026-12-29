from nodes.empty_node import EmptyNode
import pygame
from custom_types import *

from settings import NODE_ICON_PATH

import constants

class Node(EmptyNode):
    def __init__(self):
        super().__init__()
        self.name: str = "Node"
        self.children: list = []
        self.position: Vec2i = Vec2i(0, 0)
        self.last_position = Vec2i(0, 0)
        self.icon: pygame.Surface = pygame.image.load(NODE_ICON_PATH)

    def get_size(self):
        return pygame.math.Vector2(0, 0)

    def add_child(self, child):
        self.children.append(child)

    def render(self):
        for child in self.children:
            child.render()

    def update(self):
        if self.position != self.last_position:
            self.last_position = self.position
            for child in self.children:
                child.position = self.position

        for child in self.children:
            child.update()

    def icon_draw(self):
        for child in self.children:
            child.icon_draw()
        if constants.WINDOW:
            constants.WINDOW.blit(self.icon, (self.position.x, self.position.y))

    def serialize_node(self, depth=0)->str:
        indent = "    " * depth

        result = (
            f"{indent}node -> " + "{\n"
            f"{indent}    name -> {self.name}\n"
            f"{indent}    id -> {self.id}\n"
            f"{indent}    node -> {self.__class__.__name__}\n"
        )

        for child in self.children:
            result += child.serialize_node(depth + 1)

        result += f"{indent}}}\n"
        return result

    def get_icon_rect(self):
        return self.icon.get_rect(topleft=(self.position.x, self.position.y))

    def is_hovered(self):
        return self.get_icon_rect().collidepoint(pygame.mouse.get_pos())