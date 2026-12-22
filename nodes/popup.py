import threading

from nodes import Node, Button
import pygame
from custom_types import *
from custom_functions import clamp


class Popup(Node):
    def __init__(self):
        super().__init__()
        self.size: Vec2i = Vec2i(120, 120)
        self.color = Color(50, 50, 50)
        self.border_color = Color(100, 100, 100)
        self.border_width: int = 2
        self.visible: bool = True
        self.click_event: threading.Event
        self.name: str = "Popup"

        self.timeout: float = 2000.0
        self.timeout_counter: float = 0.0

        self.options: list = []

    def clear_options(self):
        self.options.clear()
        self.options_count = 0

    def add_option(self, text, action=None):
        self.options_count = len(self.options)
        b = Button()
        b.click_event = self.click_event
        b.window = self.window
        b.text = text
        b.action = action
        b.base_color = self.color


        b.hover_color = Color(clamp(self.color.r + 50, 0, 255),clamp(self.color.g + 50, 0, 255),clamp(self.color.b + 50, 0, 255))
        b.pressed_color = Color(clamp(self.color.r - 50, 0, 255),clamp(self.color.g - 50, 0, 255),clamp(self.color.b - 50, 0, 255))
        b.size = Vec2i(self.size.x, 30)

        self.options.append(b)
        self.options_count = len(self.options)
        self.update_options_position()


    def update_options_position(self):
        offset_y = 0

        for button in self.options:
            button.position = Vec2i(self.position.x, self.position.y + offset_y)

            offset_y += button.size.y
            button.update_render_data()
        self.size.y = offset_y


    def render(self):
        super().render()

        if self.visible:
            pygame.draw.rect(self.window, (self.border_color.r, self.border_color.g, self.border_color.b), (self.position.x-self.border_width/2, self.position.y-self.border_width/2, self.size.x+self.border_width, self.size.y+self.border_width), self.border_width)
            pygame.draw.rect(self.window, (self.color.r, self.color.g, self.color.b), (self.position.x, self.position.y, self.size.x, self.size.y))

            for i in self.options:
                i.render()

    def update(self, clock=""):
        super().update()

        if clock != "" and self.visible:
            self.timeout_counter += clock.get_time()
            if self.timeout_counter >= self.timeout:
                self.timeout_counter = 0.0
                self.visible = False
            else:
                self.update_options_position()

            for i in self.options:
                i.update()