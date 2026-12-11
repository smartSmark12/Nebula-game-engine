from scripts.renderItem import RenderItem

from scripts.renderer.preprocessors.novaPreprocessor import NovaRenderDataPreprocessor

class SpritePreprocessor(NovaRenderDataPreprocessor):
    def __init__(self, appInstance, rendererInstance):
        super().__init__(appInstance, rendererInstance)

    def _sort_process(self, item, itemTypeStructure:dict):
        if itemTypeStructure.get(item.metadata["sprite"]) is None:
            itemTypeStructure[item.metadata["sprite"]] = []
        itemTypeStructure[item.metadata["sprite"]].append(item)

    def initial_sort_process(self, item, layerDict):
        layerDict[item.item_type] = {}

    def _render_process(self, items:dict, renderObject):
        for sprite_source, sprite_items in items.items():
            # create texture
            self.renderer.texture_handler.create_texture_from_if_not_exists(str(id(sprite_source)), sprite_source)

            # exchange surface for texture
            for item in sprite_items:
                item.metadata["sprite"] = self.renderer.texture_handler.get_texture(str(id(sprite_source)))

            renderObject.render(sprite_items)