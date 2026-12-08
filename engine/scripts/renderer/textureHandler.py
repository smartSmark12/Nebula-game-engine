import pygame as pg
import moderngl as mgl

class TextureHandler:
    def __init__(self, appInstance):
        self.app = appInstance

        self.textures:dict[str,mgl.Texture] = {}

    def add_texture(self, textureName:str, texture:mgl.Texture, overwrite:bool=False):
        if not textureName in self.textures.keys() or overwrite:
            if type(texture) == mgl.Texture:
                self.textures[textureName] = texture
            else:
                print(f"{__name__}: couldn't add texture '{textureName}' as it isn't a ModernGL Texture")
                return

        else:
            print(f"{__name__}: couldn't add texture '{textureName}' as another texture with its name already exists (use overwrite=True to overwrite this)")
            return

    def surface_to_texture(self, surface:pg.Surface) -> mgl.Texture|None:
        try:
            ctx:mgl.Context = self.app.renderer.get_ctx()
            
            tex = ctx.texture(surface.get_size(), 4)
            tex.filter = (mgl.NEAREST, mgl.NEAREST)
            tex.swizzle = "BGRA"
            tex.write(surface.get_view("1"))

            return tex

        except:
            print(f"{__name__}: couldn't create texture from surface")
            return None

    def create_texture_from(self, textureName:str, surface:pg.Surface, overwrite:bool=False):
        tex = self.surface_to_texture(surface)

        if tex is None:
            print(f"{__name__}: couldn't create texture {textureName}")
            return

        self.add_texture(textureName, tex, overwrite)

    def create_texture_from_if_not_exists(self, textureName:str, surface:pg.Surface) -> None:
        if not self.texture_exists(textureName):
            self.create_texture_from(textureName, surface)

    def texture_exists(self, textureName:str) -> bool:
        return textureName in self.textures.keys()

    def get_texture(self, textureName:str) -> mgl.Texture|None:
        if textureName in self.textures.keys():
            return self.textures.get(textureName)

        else:
            print(f"{__name__}: couldn't find texture '{textureName}'")
            return None