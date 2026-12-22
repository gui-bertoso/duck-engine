import pygame

from nodes.node import Node
from settings import ROOT_ICON_PATH

class RootNode(Node):
    def __init__(self,):
        super().__init__()
        self.icon: pygame.Surface = pygame.image.load(ROOT_ICON_PATH)
        self.children: list = []
        self.name: str = "RootNode"