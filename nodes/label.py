import pygame
from pygame import Color

from nodes import Node


import constants

class Label(Node):
    def __init__(self):
        super().__init__()

        self.text: str = ""
        self.l_text: str = "LabelText"
        self.name: str = "Label"

        self.font_size: int = 20
        self.l_font_size: int = 0

        self.color: Color = Color(255, 255, 255)

        self.icon = pygame.image.load("node_icons/label.png")

        self.font: pygame.font.Font = pygame.font.SysFont("Arial", self.font_size)
        self.text_rendered: pygame.Surface = self.font.render(self.text, True, self.color)

    def update(self):
        if self.l_text != self.text or self.font_size != self.l_font_size:
            self.update_render_data()

    def get_size(self):
        return pygame.math.Vector2(self.text_rendered.get_width(), self.text_rendered.get_height())

    def update_render_data(self):
        self.l_text = self.text
        self.l_font_size = self.font_size

        self.font = pygame.font.SysFont("Arial", self.font_size)

        self.text_rendered = self.font.render(self.text, True, self.color)

    def render(self):
        super().render()

        constants.WINDOW.blit(self.text_rendered, (self.position.x, self.position.y))
