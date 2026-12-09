import numpy as np
import moderngl as mgl
import math

from scripts.renderer.nova_config                   import NOVA_TEXTURED_RECT_BATCH_SIZE
from scripts.renderer.dataTypes                     import NovaType as nt
from scripts.renderer.renderObjects.renderObject    import NovaRenderObject
from scripts.helper                                 import Helper

class TexturedRectRenderObject(NovaRenderObject):
    def __init__(self, app, ctx): #nt.uColorRect
        super().__init__(app, ctx, "engine/scripts/renderer/shaders/vertex/texturedRect.vert", "engine/scripts/renderer/shaders/fragment/texture.frag", np.float32, 5, 6, NOVA_TEXTURED_RECT_BATCH_SIZE)

        self.create_vao([(self.buffer, "3f 2f", "in_vert", "in_uv")])

    def render(self, items):
        i = 0
        while len(items) > NOVA_TEXTURED_RECT_BATCH_SIZE * i:
            self.add_to_render(items[NOVA_TEXTURED_RECT_BATCH_SIZE * i: NOVA_TEXTURED_RECT_BATCH_SIZE * i + NOVA_TEXTURED_RECT_BATCH_SIZE])
            self._render()

            i += 1

    def add_to_render(self, items:list):

        # get data from items
        points = []

        texture:mgl.Texture = None

        # a hack :3
        texture = items[0].metadata["sprite"]

        #print(texture)

        for item in items:

            #print(item.metadata)

            # calculate vertex pos
            rect = item.metadata["rect"]
            rotation = item.metadata["rotation"]

            if rotation != 0:
                rect = Helper.rotate_rect(rect, rotation)

                tl = self.app.gl_normalize_screen_coords(rect[0])
                tr = self.app.gl_normalize_screen_coords(rect[1])
                bl = self.app.gl_normalize_screen_coords(rect[2])
                br = self.app.gl_normalize_screen_coords(rect[3])

            else:
                tl = self.app.gl_normalize_screen_coords(rect.topleft)
                tr = self.app.gl_normalize_screen_coords(rect.topright)
                bl = self.app.gl_normalize_screen_coords(rect.bottomleft)
                br = self.app.gl_normalize_screen_coords(rect.bottomright)
                

            # quad building
            
            # tri 1
            points.extend([tl[0], tl[1], 0.0, 0.0, 0.0])
            points.extend([tr[0], tr[1], 0.0, 1.0, 0.0])
            points.extend([bl[0], bl[1], 0.0, 0.0, 1.0])

            # tri 2
            points.extend([tr[0], tr[1], 0.0, 1.0, 0.0])
            points.extend([br[0], br[1], 0.0, 1.0, 1.0])
            points.extend([bl[0], bl[1], 0.0, 0.0, 1.0])

        # send vertex array to vmem
        self.array = np.array(points, dtype=self.dataType)

        self.buffer.clear()
        self.buffer.write(self.array)
        
        #print(self.buffer.read())

        # set shader uniforms
        self.vao.program["texture0"] = 0
        texture.use(location=0)

