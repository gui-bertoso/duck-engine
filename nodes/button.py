import threading

import pygame

from enums import ButtonState
from nodes import *
from custom_types import *

import constants

class Button(Node):
    def __init__(self):
        super().__init__()

        self.name: str = "Button"

        self.base_color: Color = Color(200, 0, 0)
        self.hover_color: Color = Color(200, 100, 100)
        self.pressed_color: Color = Color(70, 0, 0)
        self.disabled_color: Color = Color(70, 50, 50)

        self.text_base_color: Color = Color(255, 255, 255)
        self.text_hover_color: Color = Color(100, 255, 100)
        self.text_pressed_color: Color = Color(100, 255, 100)
        self.text_disabled_color: Color = Color(100, 255, 100)

        self.font_size: int = 20
        self.l_font_size: int = 0

        self.font: pygame.font.Font = pygame.font.SysFont("Arial", self.font_size)

        self.size: Vec2i = Vec2i(32, 32)
        self.l_size: Vec2i = Vec2i(0, 0)

        self.l_pos: Vec2i = Vec2i(0, 0)

        self.action = None
        self.action_parameter = None

        self.state: ButtonState = ButtonState.Standard

        self.disabled: bool = False

        self.click_event: threading.Event

        self.text: str = "ButtonName"

        self.locked: bool = False

        self.l_text: str = ""

        self.rect: pygame.Rect = pygame.Rect(self.position.x, self.position.y, self.size.x, self.size.y)

    def update_render_data(self):
        self.rect = pygame.Rect(self.position.x, self.position.y, self.size.x, self.size.y)

    def render(self):
        super().render()

        color = self.base_color
        match self.state:
            case ButtonState.Standard:
                color = self.base_color
            case ButtonState.Disabled:
                color = self.disabled_color
            case ButtonState.Clicked:
                color = self.pressed_color
            case ButtonState.Hovered:
                color = self.hover_color

        if self.rect != None and constants.WINDOW != None:
            pygame.draw.rect(constants.WINDOW, tuple(color), self.rect)
            text = self.font.render(self.text, True, (self.text_base_color.r,self.text_base_color.g,self.text_base_color.b))
            rect_pos = self.rect.center
            constants.WINDOW.blit(text, (rect_pos[0]-text.get_width()/2, rect_pos[1]-text.get_height()/2))

    def update(self):
        if self.disabled:
            self.state = ButtonState.Disabled

        if self.l_size != self.size or self.position != self.l_pos or self.l_text != self.text or self.font_size != self.l_font_size:
            self.rect = pygame.Rect(self.position.x, self.position.y, self.size.x, self.size.y)
            self.font = pygame.font.SysFont("Arial", self.font_size)
            self.l_size = self.size
            self.l_pos = self.position
            self.l_text = self.text

        if self.rect.collidepoint(pygame.mouse.get_pos()):
            self.state = ButtonState.Hovered
            if self.click_event is not None:
                if self.click_event.is_set():
                    print("CLICK DETECTED")
                    self.state = ButtonState.Clicked
                    if self.action is not None:
                        if self.action_parameter is not None:
                            self.action(self.action_parameter)
                        else:
                            self.action()
        else:
            self.state = ButtonState.Standard

        if self.locked:
            self.state = ButtonState.Clicked

        super().update()