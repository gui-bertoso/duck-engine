import os
import glob
import json
import locale
import ctypes
import tkinter
from tkinter import filedialog
import functools
from queue import Queue, Empty

from custom_types import *

import settings
from enums import *

import logging

logging.basicConfig(level=logging.FATAL)

from nodes import *
from settings import *
from scene import *

import win32pdh


import pygame

import threading
import platform
import time
import psutil

import subprocess
import re
import asyncio

import constants

from nodes.terminal_node import TerminalNode

temp_tn = TerminalNode()

def print_log(message, type, indent=0):
    prefix = ""
    if type == LogType.Info:
        prefix = "[INFO]"
    elif type == LogType.Warning:
        prefix = "[WARNING]"
    elif type == LogType.Error:
        prefix = "[ERROR]"
    elif type == LogType.Debug:
        prefix = "[DEBUG]"
    elif type == LogType.Detail:
        prefix = "[+]"
    elif type == LogType.Core:
        prefix = "[CORE]"
    else:
        prefix = ""

    indentation = "      " * indent
    print(f"{indentation}{prefix} {message}")
    constants.CURRENT_LOADING_TEXT = message


class Engine:
    def __init__(self):
        print_log("Starting engine", LogType.Core)
        pygame.font.init()
        self.terminal_node_pack = None
        self.create_terminal_node_pack()

        print_log("Initializing pygame", LogType.Detail, 1)
        pygame.init()

        print_log("Creating variables", LogType.Detail, 1)
        self.inspector_property_names = None
        self.inspector_property_values = None
        self.scene_tree = None

        self.inspector_profiler_dynamic_label: Label
        self.render_thread: threading.Thread
        self.cpu_cores = None

        self.current_inspector_tab: int = 1

        self.tab_0 = None
        self.tab_1 = None
        self.tab_2 = None

        self.tab_0_state = 0
        self.tab_1_state = 0
        self.tab_2_state = 0

        self.tab_size = INSPECTOR_LEFT_PANEL_WIDTH / 3

        self.left_panel_divisor = None
        self.inspector_max_right_width = None

        self.inspector_right_width = INSPECTOR_LEFT_PANEL_WIDTH
        self.resizing_left_inspector_left_panel = False
        self.resizing_right_inspector_left_panel = False
        self.inspector_min_right_width = INSPECTOR_LEFT_PANEL_WIDTH

        self.inspector_nodes_display_size = INSPECTOR_LEFT_PANEL_WIDTH - 20
        self.inspector_nodes_node_size = self.inspector_nodes_display_size / 3

        self.inspector_selected_node = None

        self.resizing_inspector_left_panel = False
        self.can_resize_inspector_left_panel = False

        self.inspector_node_pack = None
        self.topbar_node_pack = None

        self.nodes_display = None

        self.sub_runtime_0_thread = None
        self.inspector_max_right_width = INSPECTOR_LEFT_PANEL_WIDTH * 2

        self.cpu_count = 0
        self.cpu_threads = 0
        self.cpu_name = ""

        self.gpu_count = 0
        self.gpu_name = ""
        self.gpu_total_video_memory = 0
        self.gpu_used_video_memory = 0

        self.os_arch = ""
        self.os_name = ""
        self.os_version = ""

        self.total_memory_amount = 0
        self.used_memory_amount = 0

        self.tkinter_root = None
        self.ready = False
        self.ready_percentage = 0

        self.node_properties_node_pack = None

        self.right_click_popup: Popup

        self.nodes = [
            Button,
            EmptyNode,
            Label,
            Node,
            Rect,
            ScrollableLabel,
            Sprite
        ]


        print_log("Setting variables", LogType.Detail, 1)
        self.process_thread: threading.Thread = threading.Thread(target=self.runtime_processer)
        self.process_clock: pygame.time.Clock = pygame.time.Clock()
        self.render_clock: pygame.time.Clock = pygame.time.Clock()

        self.close_event: threading.Event = threading.Event()
        self.click_event: threading.Event = threading.Event()

        self.event_queue = Queue()

        self.hardware_data_getter_thread = threading.Thread(target=self.get_hardware_data, daemon=True)

        self.current_scene = Scene()

        self.default_main_font = pygame.font.SysFont(DEFAULT_FONT, DEFAULT_MAIN_FONT_SIZE)
        self.default_title_font = pygame.font.SysFont(DEFAULT_FONT, DEFAULT_TITLE_FONT_SIZE)

        print_log("Setting runtime data", LogType.Detail, 1)
        app_id = f"ducksoftwares.duckengine.dev.{ENGINE_VERSION}"
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)

        print_log("Setting window data", LogType.Detail, 1)
        pygame.display.set_caption("Duck Engine")
        pygame.display.set_icon(pygame.image.load("node_icons/engine_icon.png"))

        print_log("Getting hardware data", LogType.Detail, 1)
        self.hardware_data_getter_thread.start()

        print_log("All ready", LogType.Core, 0)

        print_log("Starting loading screen", LogType.Core, 0)
        self.loading_screen()

    def create_scene_packs(self):
        self.create_inspector_node_pack()
        self.create_topbar_node_pack()

    def create_terminal_node_pack(self):
        self.terminal_node_pack = NodePack()

        tn = temp_tn
        tn.size = Vec2i(WINDOW_BASE_WIDTH-constants.INSPECTOR_LEFT_PANEL_WIDTH, 300)
        tn.position = Vec2i(WINDOW_BASE_WIDTH - (WINDOW_BASE_WIDTH-constants.INSPECTOR_LEFT_PANEL_WIDTH), (WINDOW_BASE_HEIGHT-300))
        tn.update_render_data()

        self.terminal_node_pack.add_node(tn)

    def create_topbar_node_pack(self):
        self.topbar_node_pack = NodePack()

        bb = ButtonsBar()
        bb.size.y = 30
        bb.size.x = WINDOW_BASE_WIDTH
        bb.position = Vec2i(0, 0)
        bb.click_event = self.click_event

        bb.background_color = Color(75, 75, 75)
        bb.pressed_color = Color(40, 40, 40)
        bb.hover_color = Color(110, 110, 110)

        bb.add_button("File")
        bb.add_button("Edit")
        bb.add_button("Scene")

        self.topbar_node_pack.add_node(bb)


    def create_inspector_node_pack(self):
        self.inspector_node_pack = NodePack()

        tp = TabsPanel()
        tp.size.y = WINDOW_BASE_HEIGHT-30
        tp.size.x = INSPECTOR_LEFT_PANEL_WIDTH
        tp.position = Vec2i(0, 30)
        tp.click_event = self.click_event

        tp.add_tab(self.create_tab_4_node_pack())
        tp.add_tab(self.create_tab_0_node_pack())
        tp.add_tab(self.create_tab_1_node_pack())
        tp.add_tab(self.create_tab_2_node_pack())
        tp.add_tab(self.create_tab_3_node_pack())

        self.inspector_node_pack.add_node(tp)

    def create_tab_0_node_pack(self):
        n = NodePack()
        n.name = f"Node"

        node = self.scene_tree.selected

        properties = vars(node) if node is not None else {}

        a = list(properties.keys())
        b = list(properties.values())

        t_text = ""
        for i2 in a:
            t_text += str(i2) + "\n"

        bt_text = ""
        for bi2 in b:
            bt_text += self.parse_property_value(bi2) + "\n"


        l = Label()
        l.position = Vec2i(160, 70)
        l.text = "Properties"
        l.update_render_data()

        sl = ScrollableLabel()
        sl.position = Vec2i(20, 100)
        sl.text = t_text
        sl.font_size = 16
        sl.update_render_data()

        sl2 = ScrollableLabel()
        sl2.position = Vec2i(220, 100)
        sl2.text = bt_text
        sl2.font_size = 16
        sl2.update_render_data()

        n.add_node(l)
        n.add_node(sl)
        n.add_node(sl2)

        self.inspector_property_names = sl
        self.inspector_property_values = sl2
        self.node_properties_node_pack = n

        return self.node_properties_node_pack

    def update_tab_0_node_pack(self):
        node = self.scene_tree.selected

        properties = vars(node) if node is not None else {}

        items = list(properties.items())

        names = "\n".join(str(key) for key, _ in items)

        values = "\n".join(self.parse_property_value(value) for _, value in items)

        self.inspector_property_names.text = names
        self.inspector_property_names.update_render_data()

        self.inspector_property_values.text = values
        self.inspector_property_values.update_render_data()

    def create_tab_1_node_pack(self):
        n = NodePack()
        n.name = f"Hardware"
        a = [
            "CPU Name",
            "CPU Cores",
            "CPU Threads",
            "",
            "GPU Name",
            "GPU Total VRAM",
            "GPU Used VRAM",
            "",
            "Total Memory",
            "used Memory",
        ]
        b = [
            f"{self.cpu_name}",
            f"{self.cpu_cores}",
            f"{self.cpu_threads}",
            "",
            f"{self.gpu_name}",
            f"{self.gpu_total_video_memory}",
            f"{self.gpu_used_video_memory}GB",
            "",
            f"{self.total_memory_amount}GB",
            f"{self.used_memory_amount}GB",
        ]

        t_text = ""
        for i2 in a:
            t_text += str(i2) + "\n"

        bt_text = ""
        for bi2 in b:
            bt_text += self.parse_property_value(bi2) + "\n"


        l = Label()
        l.position = Vec2i(160, 70)
        l.text = "Hardware"
        l.update_render_data()

        sl = ScrollableLabel()
        sl.position = Vec2i(20, 100)
        sl.text = t_text
        sl.font_size = 16
        sl.update_render_data()

        sl2 = ScrollableLabel()
        sl2.position = Vec2i(220, 100)
        sl2.text = bt_text
        sl2.font_size = 16
        sl2.update_render_data()

        n.add_node(l)
        n.add_node(sl)
        n.add_node(sl2)

        return n

    def create_tab_2_node_pack(self):
        n = NodePack()
        n.name = f"Scene"
        a = list(vars(Button()).keys())
        b = list(vars(Button()).values())

        t_text = ""
        for i2 in a:
            t_text += str(i2) + "\n"

        bt_text = ""
        for bi2 in b:
            bt_text += self.parse_property_value(bi2) + "\n"


        l = Label()
        l.position = Vec2i(160, 70)
        l.text = "Scene"
        l.update_render_data()

        ls_b = Button()
        ls_b.click_event = self.click_event
        ls_b.text = "Load Scene"
        ls_b.action = self.open_file_picker
        ls_b.action_parameter = FilePickerMode.LoadScene
        ls_b.position = Vec2i(40, 100)
        ls_b.size = Vec2i(320, 60)
        ls_b.base_color = Color(100, 100, 100)
        ls_b.hover_color = Color(50, 50, 50)
        ls_b.pressed_color = Color(150, 150, 150)
        ls_b.update_render_data()

        ss_b = Button()
        ss_b.click_event = self.click_event
        ss_b.text = "Save Scene"
        ss_b.action = self.open_file_picker
        ss_b.action_parameter = FilePickerMode.SaveScene
        ss_b.position = Vec2i(40, 200)
        ss_b.size = Vec2i(320, 60)
        ss_b.base_color = Color(100, 100, 100)
        ss_b.hover_color = Color(50, 50, 50)
        ss_b.pressed_color = Color(150, 150, 150)
        ss_b.update_render_data()

        n.add_node(l)
        n.add_node(ls_b)
        n.add_node(ss_b)

        return n

    def create_tab_3_node_pack(self):

        n = NodePack()
        n.name = f"Profiler"
        a = [
            "TickRate",
            "FrameRate",
            "",
            "TickTime",
            "FrameTime",
        ]
        b = [
            f"{constants.TICK_RATE_COUNT}",
            f"{constants.RENDER_RATE_COUNT}",
            "",
            f"{constants.RUNTIME_PROCESS_TIME}",
            f"{constants.RUNTIME_RENDER_TIME}",
        ]

        bt_text = ""
        for bi2 in b:
            bt_text += self.parse_property_value(bi2) + "\n"


        t_text = ""
        for i2 in a:
            t_text += str(i2) + "\n"


        l = Label()
        l.position = Vec2i(160, 70)
        l.text = "Profiler"
        l.update_render_data()

        sl = ScrollableLabel()
        sl.position = Vec2i(20, 100)
        sl.text = t_text
        sl.font_size = 16
        sl.update_render_data()

        sl2 = ScrollableLabel()
        sl2.position = Vec2i(220, 100)
        sl2.text = bt_text
        sl2.font_size = 16
        sl2.update_render_data()

        self.inspector_profiler_dynamic_label = sl2

        n.add_node(l)
        n.add_node(sl)
        n.add_node(sl2)

        return n

    def create_tab_4_node_pack(self):

        n = NodePack()
        n.name = f"Scene Tree"

        l = Label()
        l.position = Vec2i(160, 70)
        l.text = "Scene Tree"
        l.update_render_data()

        tv = TreeView()
        tv.position = Vec2i(30, 100)
        tv.click_event = self.click_event
        tv.set_scene(self.current_scene)

        self.scene_tree = tv

        n.add_node(l)
        n.add_node(tv)

        return n

    def open_file_picker(self, mode: FilePickerMode):
        self.tkinter_root = tkinter.Tk()
        self.tkinter_root.withdraw()

        match mode:
            case FilePickerMode.LoadNodePack:
                pass
            case FilePickerMode.SaveNodePack:
                pass
            case FilePickerMode.LoadScene:
                try:
                    filepath = filedialog.askopenfilename(
                        parent=self.tkinter_root,
                        title="Load file",
                        initialdir="my_scenes/",
                        filetypes=[
                            ("Duck Engine Scene", "*.des"),
                            ("All Files", "*.*")
                        ]
                    )
                    result = self.load_scene(filepath)
                    if result[0] == SceneLoadState.SuccessfulLoaded:
                        self.current_scene = result[1]
                finally:
                    self.tkinter_root.destroy()
                    self.tkinter_root = None
            case FilePickerMode.SaveScene:
                try:
                    filepath = filedialog.asksaveasfilename(
                        parent=self.tkinter_root,
                        title="Save file",
                        initialdir="my_scenes/",
                        initialfile="untitled",
                        defaultextension=".des",
                        filetypes=[
                            ("Duck Engine Scene", "*.des"),
                            ("All Files", "*.*")
                        ]
                    )
                    file_template = """FILETYPE SCENE
    
scene_name -> my_scene_name
scene_version -> my_scene_version
scene_id -> my_scene_id
    
children -> {
    node -> {
        name ->
        id -> 96746112644972
        node -> RootNode
    }
}
                    """
                    if filepath:
                        with open(filepath, "w", encoding="utf-8") as f:
                            f.write(self.serialize_scene(self.current_scene))
                finally:
                    self.tkinter_root.destroy()
                    self.tkinter_root = None

    def loading_screen(self):
        print_log("Creating window", LogType.Detail, 1)
        constants.WINDOW = pygame.display.set_mode((WINDOW_LOADING_WIDTH, WINDOW_LOADING_HEIGHT), vsync=VSYNC_ENABLED, display=DEFAULT_DISPLAY)

        print_log("Creating loop", LogType.Detail, 1)
        while not self.close_event.is_set():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.close_event.set()

            constants.WINDOW.fill(BACKGROUND_COLOR)

            text = self.default_title_font.render("Loading", True, DEFAULT_FONT_COLOR)
            constants.WINDOW.blit(text, (WINDOW_LOADING_WIDTH/2-text.get_size()[0]/2, WINDOW_LOADING_HEIGHT/2-text.get_size()[1]/2))

            percent = min(self.ready_percentage, 100) / 100.0
            pygame.draw.rect(constants.WINDOW, (0, 255, 0), (0, WINDOW_LOADING_HEIGHT-20, WINDOW_LOADING_WIDTH * percent, 20))

            if self.ready_percentage > 80:
                text = self.default_main_font.render("Getting ready, wait", True, DEFAULT_FONT_COLOR)
                constants.WINDOW.blit(text, (WINDOW_LOADING_WIDTH-text.get_size()[0]/2, WINDOW_LOADING_HEIGHT+DEFAULT_MAIN_FONT_SIZE))

            text = self.default_main_font.render(constants.CURRENT_LOADING_TEXT, True, DEFAULT_FONT_COLOR)
            constants.WINDOW.blit(text, (WINDOW_LOADING_WIDTH - text.get_size()[0] / 2, WINDOW_LOADING_HEIGHT + DEFAULT_MAIN_FONT_SIZE))

            pygame.display.flip()

            if self.ready:
                break

        print_log("Load complete", LogType.Core)

        print_log("Starting engine", LogType.Core)
        self.start()

    def pick_node(self, node, pos):
        for child in reversed(node.children):
            result = self.pick_node(child, pos)

            if result is not None:
                return result

        rect = node.get_icon_rect()

        if rect.collidepoint(pos):
            return node

        return None


    def start(self):
        print_log("Creating window", LogType.Detail, 1)
        constants.WINDOW = pygame.display.set_mode((WINDOW_BASE_WIDTH, WINDOW_BASE_HEIGHT), vsync=VSYNC_ENABLED, display=DEFAULT_DISPLAY)

        print_log("Creating scene packs", LogType.Detail, 1)
        self.create_scene_packs()

        print_log("Starting sub threads", LogType.Detail, 1)
        self.sub_runtime_0_thread = threading.Thread(target=self.sub_runtime_0)
        self.sub_runtime_0_thread.start()

        print_log("Creating popup data", LogType.Detail, 1)
        self.right_click_popup = Popup()
        self.right_click_popup.visible = False
        self.right_click_popup.size = Vec2i(200, 120)
        self.right_click_popup.position = Vec2i(0, 0)
        self.right_click_popup.color = Color(155, 155, 155)
        self.right_click_popup.border_color = Color(255, 255, 255)


        print_log("Starting runtimes", LogType.Detail, 1)
        self.runtime()

        print_log("Quitting pygame", LogType.Detail, 1)
        pygame.quit()

        print_log("Stopping threads", LogType.Detail, 1)
        if self.sub_runtime_0_thread.is_alive():
            self.sub_runtime_0_thread.join()
        if self.hardware_data_getter_thread.is_alive():
            self.hardware_data_getter_thread.join()
        if self.process_thread.is_alive():
            self.process_thread.join()

        print_log("Quitting engine", LogType.Core)

    def sub_runtime_0(self):
        try:
            while not self.close_event.is_set():
                self.update_dynamic_tab_1_data()
        except Exception as _e:
            print_log(f"error initiating sub runtime 0 {_e}", LogType.Error, 1)

    def runtime_renderer(self):
        print_log("Starting renderer runtime", LogType.Detail, 2)
        while not self.close_event.is_set():

            all_start_time = time.perf_counter()

            self.render_clock.tick(FRAME_RATE)

            for _ev in pygame.event.get():
                self.event_queue.put(_ev)

            constants.WINDOW.fill(BACKGROUND_COLOR)

            if self.current_scene is not None:
                self.current_scene.root_node.icon_draw()
                self.current_scene.root_node.render()
            else:
                text = self.default_main_font.render("SCENE NOT LOADED", True, DEFAULT_FONT_COLOR)
                constants.WINDOW.blit(text, (WINDOW_BASE_WIDTH-INSPECTOR_LEFT_PANEL_WIDTH*1.2, WINDOW_BASE_HEIGHT/2))

            self.inspector_node_pack.render()
            self.topbar_node_pack.render()
            self.right_click_popup.render()
            self.terminal_node_pack.render()
            pygame.display.flip()

            constants.RENDER_RATE_COUNT = self.render_clock.get_fps()
            constants.RUNTIME_RENDER_TIME = time.perf_counter() - all_start_time

    def trigger_right_button_popup(self, mode:str):
        if not self.right_click_popup.visible:
            self.right_click_popup.click_event = self.click_event
            self.right_click_popup.visible = True
            self.right_click_popup.position = Vec2i(pygame.mouse.get_pos()[0], pygame.mouse.get_pos()[1])
            self.right_click_popup.clear_options()

            if mode == "new_node":
                for node in self.nodes:
                    self.right_click_popup.add_option(node.__name__, functools.partial(self.instance_node, node))
            elif mode == "nodes_tree":
                self.right_click_popup.add_option("Delete")

    def instance_node(self, node):
        a = node()
        a.position = self.right_click_popup.position

        parent = self.scene_tree.selected
        if parent is None:
            parent = self.current_scene.root_node
        parent.add_child(a)

        print("node added to scene -> " + str(a))

        self.right_click_popup.timeout_counter = 0.0
        self.right_click_popup.visible = False

        self.update_scene_tree()

    def update_scene_tree(self):
        self.scene_tree.items.clear()
        self.scene_tree.update_scene(self.current_scene)


    def runtime_processer(self):
        print_log("Starting processer runtime", LogType.Detail, 2)
        while not self.close_event.is_set():

            all_start_time = time.perf_counter()

            self.process_clock.tick(UPDATE_RATE)

            start_time = time.perf_counter()
            self.click_event.clear()
            while True:
                try:
                    event = self.event_queue.get_nowait()
                except Empty:
                    break

                if event.type == pygame.QUIT:
                    self.close_event.set()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.click_event.set()

                        print("click")

                        if self.current_scene is not None:
                            if event.pos[0] > INSPECTOR_LEFT_PANEL_WIDTH + 5:
                                node = self.pick_node(self.current_scene.root_node, event.pos)
                                if node is not None:
                                    self.scene_tree.selected = node
                                    self.inspector_selected_node = node
                                    self.update_tab_0_node_pack()
                                    print("SELECTED NODE -> " + str(node))

                    if event.button == 3:
                        if self.current_scene:

                            print(isinstance(self.inspector_selected_node, RootNode))
                            print(self.inspector_selected_node)
                            if event.pos[0] > INSPECTOR_LEFT_PANEL_WIDTH and event.pos[0] < WINDOW_BASE_WIDTH and event.pos[1] > 30 and event.pos[1] < WINDOW_BASE_HEIGHT-300:
                                self.trigger_right_button_popup("new_node")
                            elif event.pos[0] > 0 and event.pos[0] < INSPECTOR_LEFT_PANEL_WIDTH and event.pos[1] > 30 and event.pos[1] < WINDOW_BASE_HEIGHT and self.current_inspector_tab == 1 and self.inspector_selected_node is not None and not isinstance(self.inspector_selected_node, RootNode):
                                self.trigger_right_button_popup("nodes_tree")

                if self.can_resize_inspector_left_panel:
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.inspector_right_width is not None and event.pos is not None and abs(event.pos[0] - self.inspector_right_width) <= 5:
                            self.resizing_right_inspector_left_panel = True
                    elif self.inspector_right_width is not None and event.pos is not None and event.pos[0] is not None and self.inspector_max_right_width is not None and event.type == pygame.MOUSEMOTION and self.resizing_right_inspector_left_panel:

                        self.inspector_right_width = max(self.inspector_min_right_width, min(event.pos[0], self.inspector_max_right_width))

                        constants.INSPECTOR_LEFT_PANEL_WIDTH = self.inspector_right_width

                        self.tab_size = INSPECTOR_LEFT_PANEL_WIDTH / 3

                    elif self.inspector_right_width is not None and event.pos is not None and event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                        self.resizing_right_inspector_left_panel = False

            constants.RUNTIME_EVENT_PROCESS_TIME = time.perf_counter() - start_time

            self.update_inspector_dynamic_texts()

            if self.current_scene is not None:
                start_time = time.perf_counter()
                self.current_scene.root_node.update()
                constants.RUNTIME_NODES_UPDATE_TIME = time.perf_counter() - start_time

                constants.RUNTIME_NODES_UPDATE_TIME = "SceneNotLoaded"
                constants.RUNTIME_NODE_ICONS_DRAW_TIME = "SceneNotLoaded"

            self.inspector_node_pack.update()

            self.topbar_node_pack.update()

            self.terminal_node_pack.update()

            self.right_click_popup.update(self.process_clock)

            constants.TICK_RATE_COUNT = self.process_clock.get_fps()
            constants.RUNTIME_PROCESS_TIME = time.perf_counter() - all_start_time

    def update_inspector_dynamic_texts(self):
        self.update_inspector_profiler_dynamic_texts()

    def update_inspector_profiler_dynamic_texts(self):
        b = [
            f"{constants.TICK_RATE_COUNT:.1f}/s",
            f"{constants.RENDER_RATE_COUNT:.1f}/s",
            "",
            f"{constants.RUNTIME_PROCESS_TIME*1000:.1f}ms",
            f"{constants.RUNTIME_RENDER_TIME*1000:.1f}ms",
        ]

        bt_text = ""
        for bi2 in b:
            bt_text += self.parse_property_value(bi2) + "\n"

        self.inspector_profiler_dynamic_label.text = bt_text
        self.inspector_profiler_dynamic_label.update_render_data()

    def runtime(self):
        self.process_thread.start()

        self.runtime_renderer()

    def get_hardware_data(self):
        asyncio.run(self.get_hardware_data_async())

    def update_dynamic_tab_1_data(self):
        self.update_used_video_memory()

    def update_used_video_memory(self):
        if platform.system() == "Linux":
            paths = glob.glob("/sys/class/drm/card*/device/mem_info_vram_used")
            used_video_memory = subprocess.run(["cat", paths[0]], text=True, capture_output=True, check=True)
            video_memory = float(used_video_memory.stdout) / (1024 ** 3)
            self.gpu_used_video_memory = round(video_memory, 2)
        elif platform.system() == "Windows":
            query = win32pdh.OpenQuery()
            counter_path = r"\GPU Adapter Memory(*)\Dedicated Usage"
            counter = win32pdh.AddCounter(query, counter_path)

            win32pdh.CollectQueryData(query)
            values_dictionary = win32pdh.GetFormattedCounterArray(counter, win32pdh.PDH_FMT_DOUBLE)
            win32pdh.CloseQuery(query)

            values = []
            for i in values_dictionary:
                v = values_dictionary[i]
                values.append(v)

            total_bytes = sum(values)
            value_in_gb = total_bytes / (1024 ** 3)

            self.gpu_used_video_memory = round(value_in_gb, 1)
        else:
            self.gpu_used_video_memory = -1

    def update_used_memory(self):
        self.used_memory_amount = round(psutil.virtual_memory().used / (1024 ** 3), 2)

    async def get_hardware_data_async(self):
        self.ready_percentage += 7.7
        self.cpu_cores = await self.hardware_getter(HardwareCacheType.ProcessorCores)
        self.ready_percentage += 7.7
        self.cpu_threads = await self.hardware_getter(HardwareCacheType.ProcessorThreads)
        self.ready_percentage += 7.7
        self.cpu_name = await self.hardware_getter(HardwareCacheType.Processor)
        self.ready_percentage += 7.7

        self.os_name = await self.hardware_getter(HardwareCacheType.OperatingSystem)
        self.ready_percentage += 7.7
        self.os_arch = await self.hardware_getter(HardwareCacheType.SystemType)
        self.ready_percentage += 7.7
        self.os_version = platform.version()
        self.ready_percentage += 7.7

        self.total_memory_amount = round(psutil.virtual_memory().total / (1024 ** 3))
        self.ready_percentage += 7.7
        self.update_used_memory()
        self.ready_percentage += 7.7

        self.ready_percentage += 7.7

        self.gpu_name = await self.hardware_getter(HardwareCacheType.GpuName)
        self.ready_percentage += 7.7

        self.gpu_total_video_memory = await self.hardware_getter(HardwareCacheType.GpuVideoMemory)
        self.ready_percentage += 7.7

        self.update_used_video_memory()
        self.ready_percentage += 7.7

        self.ready = True

    async def hardware_getter(self, data_type:HardwareCacheType):
        local_app_data = "cache"
        engine_cache = os.path.join(local_app_data, "duck_engine")

        if not os.path.isdir(engine_cache):
            os.mkdir(engine_cache)

        if not os.path.exists(engine_cache + "/hardware_data_cache.json"):
            os.open(engine_cache + "/hardware_data_cache.json", os.O_CREAT)
            self.create_hardware_data_cache()

        content = self.read_hardware_data_cache()
        match data_type:
            case HardwareCacheType.GpuVideoMemory:
                return content["gpu_video_memory"]
            case HardwareCacheType.GpuName:
                return content["gpu_name"]
            case HardwareCacheType.GpuChipType:
                return content["gpu_vendor"]
            case HardwareCacheType.RamTotalMemory:
                return content["memory_total"]
            case HardwareCacheType.OperatingSystem:
                return content["operational_system"]
            case HardwareCacheType.Language:
                return content["language"]
            case HardwareCacheType.Manufacturer:
                return content["vendor id"]
            case HardwareCacheType.Processor:
                    return content["model name:"]
            case HardwareCacheType.ProcessorClockSpeed:
                return content["cpu max m_hz"]
            case HardwareCacheType.ProcessorCores:
                return content["core(s) per socket:"]
            case HardwareCacheType.SystemManufacturer:
                return content["operating_system_platform"]
            case HardwareCacheType.SystemModel:
                return content["architecture"]
            case HardwareCacheType.SystemType:
                return content["operational_system"]
        return None

    @staticmethod
    def to_snake_case(name):
        name = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
        return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()

    def create_hardware_data_cache(self):
        file_path = "cache/hdc.json"
        folder_path = os.path.dirname(file_path)
        if folder_path:
            os.makedirs(folder_path, exist_ok=True)

        try:
            h_data = {}

            h_data["CacheVersion"] = settings.HDC_VERSION

            system_name = platform.system()
            h_data["OperationalSystem"] = system_name
            system_version = platform.release()
            h_data["OperationalSystemVersion"] = system_version
            system_platform = platform.platform()
            h_data["OperatingSystemPlatform"] = system_platform

            language, codification = locale.getdefaultlocale()
            h_data["Language"] = language
            h_data["LanguageCodification"] = codification

            if platform.system() == "Linux":
                lscpu_getter = subprocess.run(
                    ["lscpu", "--json"],
                    capture_output=True,
                    check=True,
                    text=True,
                    timeout=10,
                    env={**__import__("os").environ, "LC_ALL": "C"}
                )

                if lscpu_getter.returncode == 0:
                    datas = json.loads(lscpu_getter.stdout)["lscpu"]
                    for data in datas:
                        h_data[data['field']] = data['data']

                glxinfo_getter = subprocess.run(
                    "glxinfo",
                    capture_output=True,
                    check=True,
                    text=True,
                    timeout=10,
                    env={**__import__("os").environ, "LC_ALL": "C"}
                )

                if glxinfo_getter.returncode == 0:
                    brute_data = glxinfo_getter.stdout
                    vendor = re.search(r"Vendor:\s*(.+?)(?:\s*\(|$)", brute_data).group(1)
                    h_data["GpuVendor"] = vendor
                    device = re.search(r"Device:\s*(.+?)(?:\s*\(|$)", brute_data).group(1)
                    h_data["GpuName"] = device
                    video_memory = re.search(r"Video memory:\s*([0-9]+)\s*[MGB]B", brute_data).group(1)
                    h_data["GpuVideoMemory"] = str(round((int(video_memory) / 1024), 1)) + "GB"

                memory_getter = psutil.virtual_memory()
                memory_total = memory_getter.total / 1024 / 1024 / 1024

                h_data["MemoryTotal"] = str(round(memory_total, 1)) + "GB"

                h_data = {
                    self.to_snake_case(key): value
                    for key, value in h_data.items()
                }
            else:
                gpu_getter = subprocess.run(
                    [
                        "powershell",
                        "-NoProfile",
                        "-Command",
                        "Get-CimInstance Win32_VideoController | "
                        "Select-Object Name, AdapterCompatibility | ConvertTo-Json"
                    ],
                    capture_output=True,
                    check=True,
                    text=True,
                    timeout=10
                ).stdout
                gpu_data = json.loads(gpu_getter)

                if isinstance(gpu_data, list):
                    gpu_data = gpu_data[0]

                h_data["GpuName"] = gpu_data["Name"]
                h_data["GpuVendor"] = gpu_data["AdapterCompatibility"]


                gpu_memory = subprocess.run(
                    [
                        "powershell",
                        "-NoProfile",
                        "-Command",
                        r"(Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0*').'HardwareInformation.qwMemorySize'",
                    ],
                    capture_output=True,
                    check=True,
                    text=True,
                    timeout=10
                )

                h_data["GpuVideoMemory"] = str(round(int(gpu_memory.stdout.strip()) / 1024**3, 1)) + "GB"

                memory_total = psutil.virtual_memory().total / 1024**3
                h_data["MemoryTotal"] = f"{memory_total:.1f}GB"


            with open(file_path, "w") as f:
                json.dump(h_data, f, indent=4)

        except Exception as _e:
            print(f"error {_e}")

    @staticmethod
    def read_hardware_data_cache():
        file_path = "cache/hdc.json"
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data

    @staticmethod
    def parse_property_value(value):
        if isinstance(value, pygame.Color):
            return f"({value.r}, {value.g}, {value.b})"
        if isinstance(value, pygame.Surface):
            return f"{value.get_width()}x{value.get_height()}"
        if isinstance(value, pygame.Rect):
            return f"RectObj"
        if isinstance(value, list):
            return f"ListObj ({len(value)} items)"
        if isinstance(value, pygame.font.Font):
            return f"FontObj"
        if value is None:
            return f"None"
        return str(value)

    @staticmethod
    def create_scene(_scene: Scene):
        scene_name = _scene.scene_name
        scene_version = _scene.scene_version
        scene_id = _scene.scene_id

        file_template = f"FILETYPE SCENE\n\nscene_name -> {scene_name}\nscene_version -> {scene_version}\nscene_id -> {scene_id}"
        file_template += "\n\nchildren -> {\n"
        for child in _scene.nodes:
            file_template += child.serialize_node(1)

        file_template += "}"

        t_file = open(SCENES_FOLDER_PATH + scene_name + SCENE_EXTENSION, "w+")
        t_file.write(file_template)
        t_file.close()


    @staticmethod
    def serialize_scene(_scene: Scene):
        if hasattr(_scene, "scene_name"):
            scene_name = _scene.scene_name
        else:
            scene_name = "None"
        if hasattr(_scene, "scene_version"):
            scene_version = _scene.scene_version
        else:
            scene_version = "None"
        if hasattr(_scene, "scene_id"):
            scene_id = _scene.scene_id
        else:
            scene_id = "None"

        file_template = f"FILETYPE SCENE\n\nscene_name -> {scene_name}\nscene_version -> {scene_version}\nscene_id -> {scene_id}"
        file_template += "\n\nchildren -> {\n"

        if hasattr(_scene, "nodes"):
            for child in _scene.nodes:
                file_template += child.serialize_node(1)

        file_template += "}"

        return file_template

    def load_scene(self, scene_path):
        if not scene_path:
            return [SceneLoadState.PathIsNone, None]
        if not scene_path.endswith(SCENE_EXTENSION):
            return [SceneLoadState.PathIsNotScene, None]
        if not os.path.exists(scene_path):
            return [SceneLoadState.PathIsNotFound, None]

        file = open(scene_path, "r")
        brute_data = file.read()
        print(brute_data)

        extracted_datas = {}

        for line in brute_data.split("\n"):
            match = re.match(SCENE_DATA_GETTER_REGEX, line)
            if match:
                extracted_datas[match.group(1)] = match.group(2)

        print(extracted_datas)

        loaded_scene = Scene()
        try:
            loaded_scene.scene_name = extracted_datas["scene_name"]
        except KeyError:
            loaded_scene.scene_name = "NotFound"
        try:
            loaded_scene.scene_version = extracted_datas["scene_version"]
        except KeyError:
            loaded_scene.scene_version = "NotFound"
        try:
            loaded_scene.scene_id = extracted_datas["scene_id"]
        except KeyError:
            loaded_scene.scene_id = "NotFound"

        print("SCENE LOADED: -> " + str(loaded_scene))
        return [SceneLoadState.SuccessfulLoaded, loaded_scene]



if __name__ == "__main__":
    engine = Engine()
