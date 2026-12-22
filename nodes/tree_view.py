import threading

from nodes import Node
from custom_types import *
import pygame
from scene import Scene

class TreeView(Node):
    def __init__(self):
        super().__init__()
        self.items = []
        self.selected = None
        self.row_height = 24
        self.collapsed = set()
        self.parent = None
        self.name: str = "TreeView"
        self.size = Vec2i(300, 300)
        self.click_event: threading.Event
        self.indent = 20
        self.font_size = 22
        self.font = pygame.font.Font(None, self.font_size)

        self.window: pygame.Surface

    def render(self):
        for index, (item, depth) in enumerate(self.get_visible_items()):
            x = self.position.x
            y = self.position.y + index * self.row_height

            rect = pygame.Rect(x, y, self.size.x, self.row_height)

            if self.selected is item:
                pygame.draw.rect(self.window, (65, 65, 65), rect)

            x += depth * self.indent

            arrow = ""

            if item.children:
                arrow = "▶" if item.id in self.collapsed else "▼"

            text_surface = self.font.render(item.name, True, (255, 255, 255))
            arrow_surface = self.font.render(arrow, True, (255, 255, 255))

            self.window.blit(arrow_surface, (x+4, y+3))
            self.window.blit(text_surface, (x+24, y+3))

    def set_scene(self, scene:Scene):
        self.items = [scene.root_node]
        self.selected = scene.root_node

    def update_scene(self, scene:Scene):
        self.items = [scene.root_node]


    def update(self):
        if not self.click_event.is_set():
            return

        mx, my = pygame.mouse.get_pos()
        rect = pygame.Rect(self.position.x, self.position.y, self.size.x, self.size.y)

        if not rect.collidepoint(mx, my):
            return

        index = (my - self.position.y) // self.row_height
        items = list(self.get_visible_items())

        if 0 <= index < len(items):
            item, depth = items[index]

            self.selected = item

            arrow_x = self.position.x + depth * self.indent

            if item.children and arrow_x <= mx < arrow_x + 20:
                if item.id in self.collapsed:
                    self.collapsed.remove(item.id)
                else:
                    self.collapsed.add(item.id)


    def get_visible_items(self, items=None, depth=0):
        if items is None:
            items = self.items

        for node in items:
            yield node, depth

            if node.id not in self.collapsed:
                yield from self.get_visible_items(node.children, depth+1)

class TreeItem:
    def __init__(self, text, data=None):
        self.text = text
        self.data = data
        self.children = []
        self.expanded = True
        self.parent = None
