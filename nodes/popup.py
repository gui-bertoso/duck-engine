from nodes import Node, Button
import pygame
from custom_types import *


class Popup(Node):
    def __init__(self):
        super().__init__()
        self.size: Vec2i = Vec2i(120, 120)
        self.color = Color(50, 50, 50)
        self.border_color = Color(100, 100, 100)
        self.border_width: int = 2
        self.visible: bool = True

        self.timeout: float = 2000.0
        self.timeout_counter: float = 0.0

        self.options: list = []
        self.options_count: int = 0

    def clear_options(self):
        self.options.clear()
        self.options_count = 0

    def add_option(self, text, action=None):
        self.options_count = len(self.options)
        b = Button()
        b.window = self.window
        b.size.x = self.size.x
        if self.size.y != 0 and self.options_count+1 != 0:
            print(self.size.y / (self.options_count+1))

            b.size.y = self.size.y / (self.options_count+1)
        else:
            b.size.y = self.size.y
        b.text = text
        if action != None:
            b.action = action
        b.update_render_data()
        b.position = self.position
        self.options.append(b)

    def update_options_position(self):
        for obj in self.options:
            obj.position = self.position
            obj.update_render_data()


    def render(self):
        super().render()

        if self.visible:
            pygame.draw.rect(self.window, self.border_color, (self.position.x-self.border_width/2, self.position.y-self.border_width/2, self.size.x+self.border_width, self.size.y+self.border_width), self.border_width)
            pygame.draw.rect(self.window, self.color, (self.position.x, self.position.y, self.size.x, self.size.y))

            for i in self.options:
                i.render()

    def update(self, clock=""):
        super().update()

        if clock != "":
            self.timeout_counter += clock.get_time()
            if self.timeout_counter >= self.timeout:
                self.timeout_counter = 0.0
                self.visible = False
            else:
                self.update_options_position()

            for i in self.options:
                i.update()