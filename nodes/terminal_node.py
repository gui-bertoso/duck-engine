import sys

import pygame

from custom_types import *
import constants
from nodes import Node

class ConsoleCapture:
    def __init__(self, console_node: TerminalNode):
        self.size = Vec2i(0, 0)

        self.console_node = console_node
        self.original_stdout = sys.stdout

    def write(self, text):
        if text:
            self.console_node.receive_log(text)
        self.original_stdout.write(text)

    def flush(self):
        self.original_stdout.flush()


class TerminalNode(Node):
    def __init__(self):
        super().__init__()
        self.logs = []
        self.max_lines = 24
        sys.stdout = ConsoleCapture(self)
        self.font_size = 12
        self.size = Vec2i(200, 200)
        self.position = Vec2i(0, 0)
        self.background_color = Color(50, 50, 50)
        self.text_color = Color(255, 255, 255)

        self.font = None
        if pygame.font.get_init():
            self.font = pygame.font.SysFont("Arial", self.font_size)

    def update_render_data(self):
        self.font = pygame.font.SysFont("Arial", self.font_size)

    def receive_log(self, text):
        self.logs.append(text)

        if len(self.logs) > self.max_lines:
            self.logs.pop(0)

    def update(self):
        super().update()

    def render(self):

        if not pygame.get_init(): return
        if not pygame.font.get_init(): return
        if not constants.WINDOW: return
        if self.font is None: return

        super().render()

        pygame.draw.rect(constants.WINDOW, tuple(self.background_color), (self.position.x, self.position.y, self.size.x, self.size.y))

        y_offset = 0
        for log in self.logs:
            y_offset += self.font_size

            constants.WINDOW.blit(self.font.render(log, True, tuple(self.text_color)), (10+self.position.x, self.position.y+y_offset))