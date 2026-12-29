import threading

import pygame

import constants
from nodes import Node, Button
from custom_types import *

from collections.abc import Callable

class ButtonsBar(Node):
    def __init__(self):
        super().__init__()
        self.size: Vec2i = Vec2i(0, 0)
        self.background_color: Color = Color(0, 255, 0)
        self.hover_color: Color = Color(0, 150, 0)
        self.pressed_color: Color = Color(0, 100, 0)
        self.buttons_count = 0
        self.click_event: threading.Event
        self.buttons = []

    def add_button(self, text:str, action: Callable[[], None] = None):
        nb = Button()
        if action:
            nb.action = action
        nb.size = Vec2i(150, 30)
        nb.position = self.position + Vec2i(0+(150*self.buttons_count), self.position.y)
        nb.text = text
        nb.base_color = self.background_color
        nb.hover_color = self.hover_color
        nb.pressed_color = self.pressed_color
        nb.click_event = self.click_event
        nb.update_render_data()
        self.buttons.append(nb)
        self.buttons_count += 1

    def render(self):
        super().render()
        pygame.draw.rect(constants.WINDOW, tuple(self.background_color), (self.position.x, self.position.y, self.size.x, self.size.y))
        for b in self.buttons:
            b.render()

    def update(self):
        super().update()
        for b in self.buttons:
            b.update()