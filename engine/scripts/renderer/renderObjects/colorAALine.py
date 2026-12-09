import numpy as np
import moderngl as mgl

from scripts.renderer.nova_config                   import NOVA_SOLID_AALINE_BATCH_SIZE
from scripts.renderer.dataTypes                     import NovaType as nt
from scripts.renderer.renderObjects.renderObject    import NovaRenderObject

class ColorAALineRenderObject(NovaRenderObject):
    def __init__(self, app, ctx): #nt.uColorRect
        super().__init__(app, ctx, "engine/scripts/renderer/shaders/vertex/colorAALine.vert", "engine/scripts/renderer/shaders/fragment/colorAALine.frag", np.float32, 3, 2, NOVA_SOLID_AALINE_BATCH_SIZE)

        self.create_vao([(self.buffer, "3f", "in_vert")])

    def render(self, items):
        i = 0
        while len(items) > NOVA_SOLID_AALINE_BATCH_SIZE * i:
            self.add_to_render(items[NOVA_SOLID_AALINE_BATCH_SIZE * i: NOVA_SOLID_AALINE_BATCH_SIZE * i + NOVA_SOLID_AALINE_BATCH_SIZE])
            self._render(mode=mgl.LINES)

            i += 1

    def add_to_render(self, items:list):

        # get data from items
        points = []

        colors = []

        for item in items:

            # calculate vertex pos
            start = self.app.gl_normalize_screen_coords(item.metadata["start"])
            end = self.app.gl_normalize_screen_coords(item.metadata["end"])
            color = item.metadata["color"]

            # line building
            
            # line 1
            points.extend([start[0], start[1], 0.0])
            points.extend([end[0],   end[1],   0.0])

            # prepare colors for uniform
            colors.append(
                (color[0] / 255, color[1] / 255, color[2] / 255, 1.0) # essentially a vec4 of rgb + a=1
            )

        # uniform padding
        while len(colors) < NOVA_SOLID_AALINE_BATCH_SIZE:
            colors.append((1.0, 1.0, 1.0, 1.0))

        # send vertex array to vmem
        self.array = np.array(points, dtype=self.dataType)

        self.buffer.clear()
        self.buffer.write(self.array)
        
        #print(self.buffer.read())

        # set shader uniforms
        self.vao.program["cols"] = colors

