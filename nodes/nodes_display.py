import threading
from concurrent.futures import thread

import pygame

from enums import LogType
from nodes import Node
from custom_types import *
from nodes.nodes_display_node import NodesDisplayNode

from main import INSPECTOR_LEFT_PANEL_WIDTH



import constants

class NodesDisplay(Node):
    def __init__(self):
        super().__init__()
        global INSPECTOR_LEFT_PANEL_WIDTH

        self.name: str = "NodesDisplay"
        self.nodes: list = []
        self.scroll_y: int = 0
        self.rect: pygame.Rect
        self.click_event: threading.Event

        self.color: Color = Color(30, 30, 30)

        self.position: Vec2i = Vec2i(0, 0)
        self.size: Vec2i = Vec2i(120, 120)
        self.node_size: Vec2i = Vec2i(int(self.size.x / 5), int(self.size.y / 5))

    def update_rect_data(self):
        self.rect = pygame.Rect(self.position.x, self.position.y, self.size.x, self.size.y)

    def render(self):
        if self.click_event is not None:
            self.click_event.clear()
        for ev in pygame.event.get():
            if ev.type == pygame.MOUSEBUTTONDOWN:

                if self.click_event is not None:
                    self.click_event.set()
        pygame.draw.rect(constants.WINDOW, self.color, self.rect)
        for i in self.nodes:
            i.click_event = self.click_event
            i.render()

    def add_node(self, _node: NodesDisplayNode):
        i = len(self.nodes)
        column = i % 5
        row = i // 5

        x = self.rect.left + (column * self.node_size.x) + 2.5
        y = self.rect.top + (row * self.node_size.y) + 2.5

        _node.size = self.node_size

        _node.position.x = x
        _node.position.y = y

        _node.window = constants.WINDOW

        self.nodes.append(_node)
