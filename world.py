import os, random, json
from config import *

def generateWorld():
    world = [[0 for _ in range(WORLD_WIDTH)] for _ in range(TOTAL_HEIGHT)]

    # Start surface at the midpoint
    surface_y = SURFACE_Y

    for x in range(WORLD_WIDTH):
        # Small random terrain variation
        offset = random.randint(-1, 1)
        surface_y = max(SURFACE_Y - 5, min(SURFACE_Y + 10, surface_y + offset))

        for y in range(TOTAL_HEIGHT):
            # Grass level
            if y == surface_y:
                world[y][x] = 2  # grass
            # Dirt just below grass
            elif surface_y < y <= surface_y + 3:
                world[y][x] = 1  # dirt
            # Deep Stone
            elif y > surface_y + 3:
                world[y][x] = 3  # stone
            else:
                world[y][x] = 0  # Air above

    # -------------------------------------
    # --- Add Trees ---
    # -------------------------------------
    for x in range(2, WORLD_WIDTH-2):
        if random.random() < 0.03:
            # Find surface y
            for y in range(TOTAL_HEIGHT):
                if world[y][x] == 2:  # grass
                    trunk_height = random.randint(2, 4)
                    leaf_layers = 3  # number of leaf layers above trunk
                    total_tree_height = trunk_height + leaf_layers

                    # Check if there is enough space above for the tree
                    if y - total_tree_height - 1 < 0:
                        break  # Not enough space, skip this tree

                    # Build trunk
                    for t in range(trunk_height):
                        world[y - t - 1][x] = 4

                    # Build leaves
                    leaf_base = y - trunk_height - 1
                    for i in range(leaf_layers):
                        layer_y = leaf_base - i
                        for lx in range(x - (2 - i), x + (3 - i)):
                            if 0 <= lx < WORLD_WIDTH and 0 <= layer_y < TOTAL_HEIGHT:
                                if world[layer_y][lx] == 0:  # only place in air
                                    world[layer_y][lx] = 5  # leaves block
                    break
    return world

def save(save, world, playerPos, hand, inventory):
    try:
        saveData = {
            "world": world,
            "playerPos": playerPos,
            "hand": hand,
            "inventory": inventory
        }
        with open(save, "w") as f:
            f.write(json.dumps(saveData)) # optimizes save speed
        return True
    except: pass
    return False

def loadSave(save):
    if os.path.exists(save):
        with open(save, "r") as f: saveData = json.load(f)
        return saveData
    else:
        return {"world": generateWorld(), "playerPos": None, "hand": None, "inventory": {
            "1": {"item": None, "amount": 0},
            "2": {"item": None, "amount": 0},
            "3": {"item": None, "amount": 0},
            "4": {"item": None, "amount": 0},
            "5": {"item": None, "amount": 0},
            "6": {"item": None, "amount": 0},
            "7": {"item": None, "amount": 0},
            "8": {"item": None, "amount": 0},
            "9": {"item": None, "amount": 0}
        }}