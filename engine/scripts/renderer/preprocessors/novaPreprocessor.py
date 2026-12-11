from scripts.renderItem import RenderItem
from scripts.renderer.renderObjects.renderObject import NovaRenderObject

class NovaRenderDataPreprocessor:
    def __init__(self, appInstance, rendererInstance):
        self.app = appInstance
        self.renderer = rendererInstance

    # override THIS method to write a custom sorter preprocessor
    def _sort_process(self, item:RenderItem, itemTypeStructure:list):
        # this is the most basic preprocessor, as it does essentially nothing
        # with the provided items
        # these preprocessors exist mostly so you can implement your
        # own shaders without needing to rewrite the entirity of the renderer :)
        itemTypeStructure.append(item)

    def sort_process(self, item:RenderItem, itemTypeStructure):
        # itemTypeStructure could be typed as a list here, because it has been
        # created as such with the initial_sort_process
        # this will change if you decide to use your own sort process
        # regardless of if you decide to or not, do not
        # override this method, as it should be consistent among (us)
        # all preprocessors
        self._sort_process(item, itemTypeStructure)

    def initial_sort_process(self, item:RenderItem, layerDict:dict):
        # this method runs whenever the layer data doesn't exist yet
        # it should be used to initialize a new list or dict for further processing
        # there is no need to add the first item, as the sort_process
        # method runs immediately after
        layerDict[item.item_type] = []


    # override THIS method to write a custom render preprocessor
    def _render_process(self, items:list, renderObject:NovaRenderObject):
        # this method is used to preprocess items right before
        # they are rendered
        # this is useful for when you need to for example
        # change sprites for textures or otherwise
        # sort or modify data right before rendering
        # the final step is ofc the renderer call
        # which you absolutely shouldn't forget :3
        renderObject.render(items)
        

    def render_process(self, items:list, renderObject:NovaRenderObject):
        # again, do not touch this please
        # you have your internal _render_process for that stuff
        return self._render_process(items, renderObject)