# Nebula Game Framework v0.0.5r (3. 9. 2026) [NRS Nova integration]
# NGF designed by VaclavK - not for commercial use - only experiments and silly stuff >:)

## DO NOT USE mainEngine.py AS AN ENTRY POINT
## LOCATE THE EXECUTABLE IN THE TOP PARENT DIRECTORY

import pygame as pg # pygame; the game library this GF is built on
import random # used for generating random numbers
import sys # used for handling script access
sys.path.append('../engine')
import csv # used for saving and loading data into and from .csv files
import os # used for handling file access and system calls
import math # math
import moderngl as mgl # required for shader support
from array import array
from threading import Lock
import _thread
import random
from functools import partial
from time import time # for time measurement
from scripts.core.render import MainGameRender, ThreadedGameRenderer # local renderer library
from scripts.renderItem import RenderItem # local class library serving as the base for every object rendering to the screen
from scripts.functions import * # local universal functions library
from scripts.core.settings import * # local system settings
from scripts.colors import * # local library containing basic colors
from vuilib.vuilib import * # local ui QoL library
from vuilib.vui_flatpane import flatpane
from vuilib.vui_flatpane_autoconvert import convert_to_flatpane
from vuilib.vui_button import button
from vuilib.vui_interactive import InteractiveVUI
from scripts.vanimlib.val_animatedTexture import AnimatedTexture # local library for easier work with image sequences and video frames
from scripts.runtimeLogHandler import LogHandler # local library for terminal and log handling
from scripts.core.fileManager import FileManager # an older and not so great .ntd file saving and loading
from scripts.mplib.multiplayerClient import mpClient # client+network from multiplayerlib for multiplayer data handling
from scripts.tileScripts.VTileGen import VTileGenerator # useful for generating custom size maps with set content using VR (Vaclav-Random XD) distribution
from scripts.tileScripts.VTIleTerrainGen import VTileTerrainGenerator # used to generate terrain based on weights
from scripts.core.spriteHandler import SpriteHandler, SpriteHandlerJSON # local library used to handle sprite importing and rescaling
from scripts.core.animationHandler import AnimationHandler # local library used to create animations from imported sprites
from scripts.core.keyHandler import KeyHandler # local library used to handle key input changes
from scripts.core.openglHandler import OGLHandler # local library for shader support (experimental!)
from scripts.core.scenes.scene_handler import SceneHandler # local library for managing game scenes
from scripts.core.scenes.scene import Scene # scene with basic update and render functions
from scripts.alarm import Alarm # local library for frame asynchronous periodical or not waiting
from scripts.core.reactions.reactionService import ReactionService # local library for Provider-Listener Reactions
from scripts.core.reactions.reactionProvider import ReactionProvider
from scripts.core.reactions.reactionListener import ReactionListener
from scripts.raycast.raycastHandler import Raycaster # local library for raycasted lighting
from scripts.renderer.renderer import NovaRenderer # more performant render library
from scripts.renderer.textureHandler import TextureHandler # requirement of NRS Nova used to automanage the sprite -> Texture pipeline

""" from game.game import MainGame """

## example import
from scripts.tileScripts.baseBiomeWeights import baseBiomeWeights

## example cython import # lynter doesn't like "empty" folders, but it works fine
from scripts.cython.build.test import test_function # type: ignore

# something like from engine.scripts import * using https://www.google.com/url?sa=t&rct=j&q=&esrc=s&source=web&cd=&cad=rja&uact=8&ved=2ahUKEwi46Of9hr-GAxVQhf0HHXmICu4QFnoECCYQAQ&url=https%3A%2F%2Fstackoverflow.com%2Fquestions%2F1057431%2Fhow-to-load-all-modules-in-a-folder&usg=AOvVaw3vlcgC_pzadT7glu9LmH2n&cshid=1717404751563860&opi=89978449
# need to make a crash handler (official python function??)

class MainEngine:
    # pls do not touch, write your code in 'game_on_init'
    def __init__(self):
        pg.init()

        self.engine_on_init()
        self.game_on_init()

    # pls do not touch, contains only framework functions
    def engine_on_init(self):
        # default pygame-based variables
        self.is_running = True
        self.name = f"{GAME_NAME} (ngf_v:{NGF_VERSION})"
        self.clock = pg.time.Clock()
        self.dt = 0

        # engine initialization info
        print(f"starting init for {self.name}")

        # load default font
        self.default_font = pg.font.SysFont("Arial", 50)

        self.renderer_type = RENDERER_TYPE

        # debug if opengl crashes
        print("OpenGL/ModernGL mode: ", self.get_renderer_type())

        # creates pygame window
        ## need to redo this part

        self._create_window(self.get_renderer_type())

        # rendering setup
        self.render_layers = RENDER_LAYERS # change in setting file (engine -> scripts -> core -> settings.py)

        self.LAYER_UI_TOP = 9

        self.animations_to_render = []
        self.to_render = []
        self.to_render_full = [] # for use in multithreaded rendering; no touchy >:3
        self.sprites = {}
        self.animations = {}

        self.sprite_handler = SpriteHandlerJSON(self)
        self.sprite_handler.get_scale() # gets the real screen scale for different resolutions (use self.sprite_handler.real_scale_sprite())
        self.sprite_handler.initial_load()

        self.animation_handler = AnimationHandler(self)
        self.animation_handler.initial_load() # must be after the sprite_handler init

        self.thread_lock = Lock() # shared lock for multithreading

        # texture handler
        self.texture_handler = TextureHandler(self)

        # assigns the self.renderer
        self._create_renderer(self.get_renderer_type())

        # key handler setup
        self.keyhandler = KeyHandler(self) # change keybinds in keyhandler.py
        self.keyhandler.initial_setup()

        # scene handler setup
        self.scene_handler = SceneHandler(self)
        self.scene_handler.addScene(Scene(self, "main"))

        # reaction service setup
        self.reactionService = ReactionService(self)

        self.reactionService.add_provider("frameUpdate", ReactionProvider())
        self.reactionService.add_provider("sceneChange", ReactionProvider())

        # raycaster setup
        self.raycaster = Raycaster(self)

        self.create_examples()

        # logger setup
        self.create_runtime_logger()

        ## mouse last pressed status?? Why here?
        self.mouse_last = 0

        # debug metrics
        self.ngf_debug_metrics = {}

        self.ngf_debug_metrics["frame"] = 0
        self.ngf_debug_metrics["start_time"] = time() * 1000 # to get milliseconds
        self.ngf_debug_metrics["time"] = 0

        self.reactionService.get_provider("frameUpdate").add_listener(ReactionListener(self.update_debug_metrics))

    # write your game on_init here
    def game_on_init(self):
        self.scene_handler.getActiveScene().update = self.load_sounds ## TEMP TODO: REMOVE

        # your game code here
        pass

    def gl_normalize_screen_coords(self, coords:tuple[float|int, float|int]) -> tuple[float|int, float|int]:
        return ((coords[0] / WIDTH) * 2 - 1, ((coords[1] / HEIGHT) * 2 - 1) * -1)

    def _create_renderer(self, renderer_type:int):
        if renderer_type == 0 or renderer_type == 1:
            if MULTITHREADED_RENDERING:
                self.renderer = ThreadedGameRenderer(self, self.thread_lock)
            else:
                self.renderer = MainGameRender(self)

        elif renderer_type == 2:
            self.renderer = NovaRenderer(self, self.thread_lock)

    def _create_window(self, renderer_type:int):
        flags = 0
        
        # set flags
        if IN_FULLSCREEN:
            flags = flags | pg.FULLSCREEN

        if renderer_type == 1 or renderer_type == 2:
            flags = flags | pg.OPENGL | pg.DOUBLEBUF


        # create window
        if renderer_type == 1:
            self.render_window = pg.display.set_mode(RESOLUTION, flags)
            self.window = pg.Surface(RESOLUTION)

        elif renderer_type == 2:
            self.window = pg.display.set_mode(RESOLUTION, flags)

        else:
            self.window = pg.display.set_mode(RESOLUTION, flags)

        # opengl setup
        self.ogl_handler = OGLHandler(self)
        if renderer_type == 1:
            self.ogl_handler.OGL_init()

    def get_renderer_type(self) -> int:
        return self.renderer_type

    def create_runtime_logger(self):
        self.logger = LogHandler()

    def ext_append_to_log(self, message):
        self.logger.add_to_log(message)

    def collect_logs(self):
        for module in [self.renderer.render_get_log()]:
            for item in module:
                self.ext_append_to_log(item)

    def print_log(self):
        self.logger.print_log()

    def take_over_runtime_logger(self, place):
        print(f"{place}: Taking over runtime log handler")

    def return_to_runtime_logger(self, place):
        print(f"{place}: Returning to runtime log handler")

    def create_examples(self):

        # vui example
        """ example_imgs = []
        example_imgs.append((flatpane("img", self.sprites, sprite="space_back").sprite, (0, 0)))
        for i in range(3):
            for j in range(4):
                example_imgs.append((flatpane("img", self.sprites, sprite="space_button").sprite, (200*j+10, 110*i+10))) """

        """ self.vui_example = VUILib.create_static_vui((RESOLUTION[0]//2, RESOLUTION[1]//2), False, (4*200+10, 3*110+10), example_imgs, True, 5) """

        """ # animation example
        example_anim = AnimatedTexture(convert_to_flatpane({"anim0":self.sprites["anim0"], "anim1":self.sprites["anim1"], "anim2":self.sprites["anim2"]}), 1) """

    	# vtilemap examples
        #self.color_examples = [lime, green, gray, yellow, blue]

            # vtile diamond map
        """ self.vtilemap_example = VTileGenerator.generateMap((38*4, 22*4), [0, 1, 2, 3, 4], "square", 20) """ # 38, 22; vk, square

            # vtile randomdist map
        """ mapsize = (38*6, 22*6)
        self.vtilemap_example = VTileGenerator.createEmptyMap(mapsize)
        self.vtilemap_example = VTileGenerator.placeStartingPoints(self.vtilemap_example, [0, 1, 2, 3, 4], 40)
        self.vtile_timer = 0 """

            # vtile terrain map full
        #self.vtilemap_example = VTileTerrainGenerator.generateTerrainMap((38*5, 22*5), None, 4.5, 1) # stability = 2

            # vtile terrain map generable
        """ self.mapSize = (38*6, 22*6)
        self.vtilemap_example = VTileTerrainGenerator.createEmptyMap(self.mapSize)
        self.vtilemap_example = VTileTerrainGenerator.placeStartingPoint(self.vtilemap_example, VTileTerrainGenerator.loadBaseBiomes()[0])
        self.vtile_timer = 0 """

        #self.tile_width = WIDTH/len(self.vtilemap_example[0])
        #self.tile_height = HEIGHT/len(self.vtilemap_example)

        #self.draw_screen = pg.Surface((WIDTH, HEIGHT))
        #self.drawn = False

        """ # raycaster example
        self.raycaster.create_walls()
        self.raycaster.recalculate_walls()
        self.raycaster.add_source((100, 100), 180)
        self.scene_handler.getScene("main").update = self.raycaster.update
        self.scene_handler.getScene("main").render = self.raycaster.render """

    def update_alarms(self):
        for alarm in self.alarms:

            if self.alarms[alarm].getRemoveSchedule():
                del self.alarms[alarm] # idk

            self.alarms[alarm].checkTimeout(self.dt)

    def pause_alarm(self, alarmId:int):
        self.alarms[alarmId].pauseAlarm()

    def unpause_alarm(self, alarmId:int):
        self.alarms[alarmId].unpauseAlarm()

    def add_alarm(self, alarmName:str, alarmTime:int|float, timeoutFunction, repeatAlarm:bool):
        alarm = Alarm(alarmName, alarmTime, timeoutFunction, repeatAlarm)
        self.alarms[id(alarm)] = alarm

        return id(alarm)

    def remove_alarm(self, alarmId:int):
        self.alarms[alarmId].removeAlarm()

    def render_examples(self):
        """ fp = flatpane("img", self.sprites, sprite="atmo", position=(100, 100))
        self.to_render.append(RenderItem("sprite", 5, {"sprite":fp.sprite, "rect":(100, 100, 100, 100)})) """

        """ self.vui_example.metadata["rect"].x, self.vui_example.metadata["rect"].y = self.mouse_info[0]
        self.to_render.append(self.vui_example) """

        """ for i in range(1):
            bruh = RenderItem("poly", 4, {"width":0, "points":[(0, 100), (100, 0), (200, 100), (300, 0), (400, 100), (200, 400)], "color":red})
            self.to_render.append(bruh)
            ili = RenderItem("poly", 2, {"width":0, "points":[(0, 0), (0, 400), (400, 400), (400, 0)], "color":lmagenta})
            self.to_render.append(ili)
            dolni = RenderItem("circle", 3, {"center":(200, 200), "radius":(200), "color":orange})
            self.to_render.append(dolni) """
        """ heh = RenderItem("text", 5, {"no_bg":True, "font":("Arial", 120), "color":cyan, "text":str(round(self.clock.get_fps()))})
        Datablock.render_data.append(heh) """
        """ self.to_render.append(RenderItem("sprite", 4, {"sprite":self.sprites["atmo"], "rect":[pg.mouse.get_pos()[0]+random.randint(0, 240), pg.mouse.get_pos()[1]+random.randint(0, 240), WIDTH, HEIGHT]})) """

        """ self.vtile_timer += self.dt
        if self.vtile_timer >= .1:
            self.vtile_timer = 0
            try:
                #self.vtilemap_example = VTileGenerator.propagateNextStep(self.vtilemap_example)[0]
                #self.vtilemap_example = VTileGenerator.propagateNextStepFullchance(self.vtilemap_example)[0]
                self.vtilemap_example, nic, overlayMap = VTileTerrainGenerator.propagateNextStep(self.vtilemap_example, VTileTerrainGenerator.loadBaseBiomes(), baseBiomeWeights, 5) # 1 - chaos, 7 - grass
            except: pass """

        """ for y in range(len(self.vtilemap_example)):
            for x in range(len(self.vtilemap_example[y])):
                if self.vtilemap_example[y][x] != -1:
                    self.to_render.append(RenderItem("rect", 3, {"rect":(x*(self.tile_width), y*self.tile_height, self.tile_width, self.tile_height), "color":self.color_examples[self.vtilemap_example[y][x]]})) """
        
        """ if not self.drawn:
            for y in range(len(self.vtilemap_example)):
                for x in range(len(self.vtilemap_example[y])):
                    if self.vtilemap_example[y][x] != -1:
                        pg.draw.rect(self.draw_screen, self.color_examples[self.vtilemap_example[y][x]], pg.Rect(x*self.tile_width, y*self.tile_height, self.tile_width, self.tile_height))
            self.drawn = True """

        """ draw_buffer = VTileTerrainGenerator.createEmptyMap(self.mapSize)
        try:
            for rewrite in overlayMap:
                draw_buffer[rewrite[0]][rewrite[1]] = rewrite[2]

            overlayMap.clear()

            for y in range(len(draw_buffer)):
                for x in range(len(draw_buffer[y])):
                    if draw_buffer[y][x] != -1:
                        pg.draw.rect(self.draw_screen, self.color_examples[draw_buffer[y][x]], pg.Rect(x*(self.tile_width), y*self.tile_height, self.tile_width, self.tile_height))
        except:pass """
        """ self.draw("sprite", 3, {"rect":(0, 0, WIDTH, HEIGHT), "sprite":self.draw_screen}) """

        """ # update raycaster pos
        self.raycaster.sources[0].pos = self.mouse_info[0] """

    def render_fps(self):
        
        self.draw("text", self.LAYER_UI_TOP, {"no_bg":True, "font":self.default_font, "color":white, "text":str(int(self.clock.get_fps()))})

    def do_physics(self):
        pass
                        
    def load_sounds(self):
        pass

    def get_keybind_pressed(self, keybind:str):
        return self.keybinds_pressed[keybind]
    
    def get_keybind_changed(self, keybind:str):
        return self.keybinds_changed[keybind]
    
    def get_keybind_just_pressed(self, keybind:str):
        return self.get_keybind_pressed(keybind) and self.get_keybind_changed(keybind)

    def get_keybind_keycode_name(self, keybind:str):
        return self.keyhandler.keybind_keycode_names[keybind]

    def register_keybind(self, keybind_name:str, keycode:int):
        self.keyhandler.register_keybind(keybind_name, keycode)

    def unregister_keybind(self, keybind_name:str, keycode:int):
        self.keyhandler.unregister_keybind(keybind_name, keycode)

    def update_debug_metrics(self):
        self.ngf_debug_metrics["frame"] += 1
        self.ngf_debug_metrics["time"] = (time() * 1000) - self.ngf_debug_metrics["start_time"]

    def render(self):
        if MULTITHREADED_RENDERING:
            # set caption
            try:
                pg.display.set_caption(f"{self.name}: ({int(self.clock.get_fps())} UPS / {int(self.renderer.clock.get_fps())} FPS)")
            except: pass

            # update full render data
            with self.thread_lock:
                self.to_render_full = self.to_render.copy()

            # render last updated window with opengl
            if RENDERER_TYPE == 1: # such a stupid implementation >:(
                #pass # why are we doing this twice? ## why the heck not tho

                with self.thread_lock:
                    self.ogl_handler.frame_tex = self.ogl_handler.surf_to_tex(self.window)
                self.ogl_handler.frame_tex.use(0)
                self.ogl_handler.program["tex"] = 0
                self.ogl_handler.render_object.render(mode=mgl.TRIANGLE_STRIP)
                
                pg.display.flip()

                self.ogl_handler.frame_tex.release()

        else:
            pg.display.set_caption(f"{self.name}: ({int(self.clock.get_fps())} FPS)")

            self.renderer.render(self.to_render)

    def draw(self, itemType:str, layer:int, metadata:dict):
        self.to_render.append(RenderItem(self, itemType, layer, metadata)) # autotransfers metadata into ## haha idk what was supposed to be here

    def handle_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.is_running = False

        self.keyhandler.update_keys()

    def update(self):
        self.to_render.clear()
        self.dt = self.clock.tick(FPS_LOGIC_LIMIT) / 1000

        # refresh mouse information
        mouse_pressed = pg.mouse.get_pressed()

        mouse_changed = mouse_pressed[0] != self.mouse_last

        self.mouse_last = mouse_pressed[0]

        self.mouse_info = (pg.mouse.get_pos(), mouse_pressed, mouse_changed)

        # fire the frameUpdate Reaction
        self.reactionService.trigger_provider("frameUpdate")

        # do main game logic
        self.do_logic()

        # update and render active scene
        self.scene_handler.updateScene()
        self.scene_handler.renderScene()

        # post frame stuff
        self.render_fps()
        self.collect_logs()
        self.print_log() # print and clear log of current cycle

    def do_logic(self): # all non-engine related logic should go here
        # only renders integrated examples
        #self.render_examples()

        #self.animations["example_anim"].anim_pos = (self.mouse_info[0][0], self.mouse_info[0][1])

        #self.animations_to_render.append("example_anim")

        for i in range(1):
            pass
            self.draw("rect", 2, {"rect":pg.Rect(20, 40, 400, 200), "color":blue})
            self.draw("rect", 1, {"rect":pg.Rect(40, 60, 400, 200), "color":magenta})
            self.draw("rect", 1, {"rect":pg.Rect(800, 100, 100, 100), "color":yellow})

            self.draw("sprite", 3, {"rect":pg.Rect(100 + 0 * i, 100 + 0 * i, 400, 208), "sprite":self.sprites["atmo"], "rotation":(self.ngf_debug_metrics["time"] / 10)})
            self.draw("sprite", 3, {"rect":pg.Rect(200 + math.cos(self.ngf_debug_metrics["time"] / 100) * 150 + 500, 100 + 0 * i, 192, 108), "sprite":self.sprites["space_button"], "rotation":math.sin(self.ngf_debug_metrics["time"] / 100) * 20})
            
            self.draw("aaline", 2, {"start":(500,100), "end":(750,200), "color":red})
            self.draw("aaline", 2, {"start":(750,200), "end":(750,400), "color":red})
            self.draw("aaline", 2, {"start":(750,400), "end":(500,500), "color":red})
            self.draw("aaline", 2, {"start":(500,500), "end":(250,400), "color":red})
            self.draw("aaline", 2, {"start":(250,400), "end":(250,200), "color":red})
            self.draw("aaline", 2, {"start":(250,200), "end":(500,100), "color":red})

            self.draw("aaline", 2, {"start":(500,500), "end":(500,300), "color":red})
            self.draw("aaline", 2, {"start":(500,300), "end":(750,200), "color":red})
            self.draw("aaline", 2, {"start":(500,300), "end":(250,200), "color":red})

            self.draw("rect", 2, {"rect":pg.Rect(self.mouse_info[0][0], self.mouse_info[0][1], 400, 200), "color":cyan})

            self.draw("circle", 1, {"center":(400 + math.cos(self.ngf_debug_metrics["time"] / 1000) * 100, 400 + math.sin(self.ngf_debug_metrics["time"] / 200) * 50), "color":red, "radius":100, "width":5})
            
            self.draw("smooth_circle", 1, {"center":(600, 400), "color":red, "radius":100, "width":10})

            self.draw("triangle", 2, {"points":[(1000, 100), (1300, 120), (1030, 300)], "color":green})
            self.draw("triangle", 2, {"points":[(1000, 350), (1300, 380), (1030, 480 + math.sin(self.ngf_debug_metrics["time"] / 1000) * 150)], "color":lime})

        pass
 
    def run(self):
        while self.is_running:
            self.handle_events()
            self.update()
            self.animation_handler.render_animations()
            self.render()
        pg.quit()
        sys.exit()

def runGame():
    global app
    app = MainEngine()
    app.run()