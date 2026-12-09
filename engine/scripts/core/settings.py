NGF_VERSION = "0.0.5r"
GAME_NAME = "Placeholder_name"

WIDTH = 1920
HEIGHT = 1080

RESOLUTION = (WIDTH, HEIGHT)
IN_FULLSCREEN = False

EXTENDED_DEBUG_ENABLED = False

# rendering options
FPS_LOGIC_LIMIT:int = 0#400#120           # limits UPS ## TBA
FPS_RENDER_LIMIT:int = 0            # limits rendered FPS
SYNC_UPS_FPS:bool = 0#1               # should client synchronize UPS and FPS? (leads to better UPS-FPS ratio) - EXPERIMENTAL!!
RENDER_LAYERS:int = 10              # set how many layers your game uses; start from 0, empty layers usually don't impact performance much
MULTITHREADED_RENDERING:bool = False # use a newer multithreaded rendering method - EXPERIMENTAL

RENDERER_TYPE = 2                   # 0 - pygame rendering (legacy/compatibility) | 1 - pygame rendering + opengl implementation for shader support (currently resource heavy) | 2 - Nebula Render Service "Nova" (fully custom ModernGL renderer - the default)
DEFAULT_SHADER_PATH:str = "./engine/shaders/default" # only for pygame + OpenGL ! adds '.vert' & '.frag' automatically

DEFAULT_SPRITE_PATH:str = "./engine/scripts/sprites_to_load.py"
DEFAULT_SPRITE_JSON_PATH:str = "./engine/scripts/json/sprites_to_load.json"
DEFAULT_ANIMATION_PATH:str = "./engine/scripts/animations_to_create.py"

# scene settings
DEFAULT_SCENE_NAME = "main"         # the default rendered scene

# server settings
SERVER_CONNECTIONS:int = 4          # max connections the server will expect at start
SERVER_DATA_SIZE:int = 1024*16      # max bytesize the client will send and accept
SERVER_UPS:int = 60
SERVER_DELTA:float = (1000/SERVER_UPS)/1000   # minimum time delay between sending packets
SERVER_TIMEOUT:int = 5              # max time of no response from server before kicking player

# server debug settings
SERVER_LOCAL_SERVER:bool = 1         # whether to connect to a local server or to an external one
SERVER_IP:str = None                # external server IP