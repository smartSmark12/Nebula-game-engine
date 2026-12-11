# Nebula Render Service Nova v0.0.1
# configs provided by nova_config.py

from array import array
import pygame as pg
import moderngl as mgl
import numpy as np
import _thread
from threading import Lock
import os

from scripts.renderer.nova_config                               import *
from scripts.core.settings                                      import *
from scripts.renderItem                                         import RenderItem
from scripts.renderer.dataTypes                                 import NovaType as nt

from scripts.renderer.renderObjects.untexturedColorRect         import UntexturedColorRectRenderObject
from scripts.renderer.renderObjects.texturedRect                import TexturedRectRenderObject
from scripts.renderer.renderObjects.colorCircle                 import ColorCircleRenderObject
from scripts.renderer.renderObjects.smoothColorCircle           import SmoothColorCircleRenderObject
from scripts.renderer.renderObjects.colorTriangle               import ColorTriangleRenderObject
from scripts.renderer.renderObjects.colorAALine                 import ColorAALineRenderObject
from scripts.renderer.textureHandler                            import TextureHandler

from scripts.renderer.preprocessors.novaPreprocessor            import NovaRenderDataPreprocessor
from scripts.renderer.preprocessors.spritePreprocessor          import SpritePreprocessor

class NovaRenderer:
    def __init__(self, app, thread_lock:Lock):

        # initialization debug info
        print(f"\n{__name__}: NRS Nova v{NOVA_VERSION} for Nebula v{NGF_VERSION}")

        self.app = app

        self._request_high_performance_gpu()

        self.lock:Lock = thread_lock
        self.window = app.window
        self.layers = self.app.render_layers

        self.texture_handler:TextureHandler = self.app.texture_handler

        self.to_render:list = []

        self.current_log:list = []

        # prepare modernGL prerequisities
        self.ctx = mgl.create_context()
        self.ctx.disable(mgl.CULL_FACE) # not needed for 2D either way
        self.ctx.enable(mgl.BLEND) # enables alpha

        # version debug info
        print(f"using ModernGL via OpenGL (version {self.ctx.info['GL_VERSION']})")

        # cpu-gpu memory init
        self.render_objects = {}
        self._register_render_objects()

        # register sorting and rendering preprocessors
        self.render_preprocessors = {}
        self._register_preprocessors()

        # start the secondary render thread ## should be last to prevent random behavior
        #_thread.start_new_thread(self.render_thread)


    def _request_high_performance_gpu(self):
        
        # gpu shenanigans (works only on linux)
        os.environ["__NV_PRIME_RENDER_OFFLOAD"] = "1"
        os.environ["__GLX_VENDOR_LIBRARY_NAME"] = "nvidia"
        os.environ["DRI_PRIME"] = "1"

    # RENDER OBJECTS
    def _register_render_objects(self) -> None:
        # likely need a single-item texture rendering buffer, cause i don't know shis about 2D GPU rendering
        # but i can still have multiple untextured items rendered at once, cause GPU VMEM packing

        self.register_render_object("rect", UntexturedColorRectRenderObject)
        self.register_render_object("sprite", TexturedRectRenderObject)
        self.register_render_object("circle", ColorCircleRenderObject)
        self.register_render_object("smooth_circle", SmoothColorCircleRenderObject)
        self.register_render_object("triangle", ColorTriangleRenderObject)
        self.register_render_object("aaline", ColorAALineRenderObject)

    def register_render_object(self, objectType:str, renderObjectClass):

        if self.render_objects.get(objectType) == None:
            try:
                self.render_objects[objectType] = renderObjectClass(self.app, self.ctx)

            except Exception as e:
                print(f"{__name__}: render object couldn't be registered ({e})")

        else:
            print(f"{__name__}: render object for '{objectType}' couldn't be registered; another render object had already been registered for this render item type")

    def _register_preprocessors(self) -> None:
        self.register_preprocessor("rect", NovaRenderDataPreprocessor)
        self.register_preprocessor("circle", NovaRenderDataPreprocessor)
        self.register_preprocessor("smooth_circle", NovaRenderDataPreprocessor)
        self.register_preprocessor("triangle", NovaRenderDataPreprocessor)
        self.register_preprocessor("aaline", NovaRenderDataPreprocessor)

        self.register_preprocessor("sprite", SpritePreprocessor)

    def register_preprocessor(self, objectType:str, preprocessorClass):
        if self.render_preprocessors.get(objectType) == None:
            try:
                self.render_preprocessors[objectType] = preprocessorClass(self.app, self)

            except Exception as e:
                print(f"{__name__}: render preprocessor couldn't be registered ({e})")

        else:
            print(f"{__name__}: render preprocessor for '{objectType}' couldn't be registered; another render preprocessor had already been registered for this render item type")
        

    ## SHADERS
    def get_ctx(self) -> mgl.Context:
        return self.ctx

    def surf_to_tex(self, surf) -> mgl.Texture:
        tex = self.ctx.texture(surf.get_size(), 4)
        tex.filter = (mgl.NEAREST, mgl.NEAREST)
        tex.swizzle = "BGRA"
        
        tex.write(surf.get_view("1"))

        return tex


    ## RENDERING
    def render_thread(self):
        self.clock = pg.time.Clock()
        self.dt = 0

        while self.app.is_running:
            if SYNC_UPS_FPS:
                self.dt = self.clock.tick(self.app.clock.get_fps()) / 1000
            else:
                self.dt = self.clock.tick(FPS_RENDER_LIMIT) / 1000

            with self.lock:
                self.app.to_render_full.append(RenderItem("text", self.app.LAYER_UI_TOP, {"no_bg":True, "color":(255, 0, 0), "rect":pg.Rect(10, 50, 0, 0), "text":"REN: "+str(round(self.clock.get_fps()))}))
        
            #with self.lock:
                if self.app.to_render_full != None and self.app.to_render_full != []:
                    self.to_render = self.app.to_render_full.copy()

            self.render(self.to_render)

    def split_render_data(self, to_render:list) -> dict[dict]:

        layer_data = {}

        # formatted as
        # layer_data = {
        #   0: {
        #       "rect": [<item>, <item>, <item>, ...],
        #       "sprite": {
        #                   "<spritehash>":[<item>, ...],
        #                 },
        #       ...
        #   },
        #   ...
        # }

        # split by render data
        for layer in range(self.app.render_layers):
            layer_data[layer] = {}

        for item in to_render:

            if item.item_type in self.render_preprocessors.keys():
                try:
                    # if the initial sort process hasn't run yet, run it
                    if layer_data[item.layer].get(item.item_type) is None:
                        self.render_preprocessors.get(item.item_type).initial_sort_process(item, layer_data[item.layer])
                        self.render_preprocessors.get(item.item_type).sort_process(item, layer_data[item.layer][item.item_type])
                    else:
                        self.render_preprocessors.get(item.item_type).sort_process(item, layer_data[item.layer][item.item_type])

                except Exception as e:
                    self.current_log.append(
                        f"{__name__}: failed to run sort preprocessor for item of type '{item.item_type}'. Error:\n{e}"
                    )

            else:
                if not NOVA_SHUT_UP:
                    print(f"{__name__}: no sort preprocessor found for item of type '{item.item_type}', did you forget to register it?")

        return layer_data



        # 84


    def render(self, to_render):

        # split render data
        layer_data = self.split_render_data(to_render)

        # clear fbo
        self.ctx.clear(0.0, 0.0, 0.0, 1.0)

        for layer, layer_items in layer_data.items():
            for item_type, items in layer_items.items():
                if item_type in self.render_preprocessors.keys():
                    if item_type in self.render_objects.keys():
                        try:
                            self.render_preprocessors[item_type].render_process(items, self.render_objects[item_type])

                        except Exception as e:
                            print(f"{__name__}: failed to render items of type '{item_type}' using a render preprocessor; check metadata and preprocessor parameters. Error:\n{e}")
                    else:
                        if not NOVA_SHUT_UP:
                            print(f"{__name__}: no render object found for item of type '{item_type}', did you forget to register it?")
                else:
                    if not NOVA_SHUT_UP:
                        print(f"{__name__}: no render preprocessor found for item of type '{item_type}', did you forget to register it?")


        # wait for the gpu to finish drawing
        self.ctx.finish()

        with self.lock:
            pg.display.flip()
    
    def render_get_log(self) -> list:
        with self.lock:
            send_log = self.current_log.copy()
            self.current_log.clear()
        return send_log