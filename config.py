saveName = "save.json"

SCREEN_WIDTH, SCREEN_HEIGHT = 1200, 700
TILE_SIZE = 40
WORLD_HEIGHT = 30
WORLD_WIDTH = 5000
WORLD_DEPTH = 5000
SURFACE_Y = SCREEN_HEIGHT // TILE_SIZE // 2     # middle of screen in tiles
TOTAL_HEIGHT = SURFACE_Y + WORLD_DEPTH
GRAVITY = 0.5
JUMP_STRENGTH = -7
PLAYER_SPEED = 4

HOTBAR_HEIGHT = 60
HOTBAR_SLOT_SIZE = 50
HOTBAR_MARGIN = 5

SKY = (135, 206, 235)
PLAYER_COLOR = (255, 255, 0)

BLOCKS = {
    0: {"name": "Air", "color": (135, 206, 235), "hardness": 0},
    1: {"name": "Dirt", "color": (139, 69, 19), "hardness": 1},
    2: {"name": "Grass", "color": (34, 139, 34), "hardness": 1},
    3: {"name": "Stone", "color": (100, 100, 100), "hardness": 3},
    4: {"name": "Wood", "color": (160, 82, 45), "hardness": 2},
    5: {"name": "Leaves", "color": (34, 139, 34), "hardness": 1},
}

RECIPES = {
    "Wooden Pickaxe": {"ingredients": {4: 3}, "hand": "Wood"}
}