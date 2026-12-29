import pygame

from nodes import Node
from settings import NONE_ICON_PATH


class Sprite(Node):
    def __init__(self):
        super().__init__()
        self.texture: pygame.Surface | None = None
        self.name: str = "Sprite"
        self.icon: pygame.Surface = pygame.image.load("node_icons/sprite_without_texture.png")

    def update(self):
        if self.texture == None:
            self.icon: pygame.Surface = pygame.image.load("node_icons/sprite_without_texture.png")
        else:
            self.icon: pygame.Surface = pygame.image.load("node_icons/sprite_with_texture.png")


    def render(self):
        super().render()

    def set_texture(self, path):
        self.texture = pygame.image.load(path)

    def set_alpha(self, alpha):
        self.texture.set_alpha(alpha)