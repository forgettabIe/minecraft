import sys, pygame, random
from config import *
from world import loadSave, save

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("2D Minecraft")
clock = pygame.time.Clock()

# -------------------------------------
# --- Load World & Player ---
# -------------------------------------
saveData = loadSave(saveName)
world = saveData["world"]
playerPos = saveData["playerPos"]
hand = saveData["hand"]
inventory = saveData["inventory"]

# -------------------------------------
# --- Pickaxe Classes ---
# -------------------------------------
class Pickaxe:
    class Hand:
        tag = "Hand"
        damage = 1
        power = 2

    class Wood:
        tag = "Wooden Pickaxe"
        damage = 2
        power = 3

# -------------------------------------
# --- Player Class ---
# -------------------------------------
class Player:
    def __init__(self, x, y, hand, inventory):
        self.rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE * 2)
        self.vel_y = 0
        self.on_ground = False
        self.hand = Pickaxe.Hand if hand is None else self.getHand(hand)
        self.inventory = inventory

    def getHand(self, hand_tag):
        if hand_tag == Pickaxe.Hand.tag:
            return Pickaxe.Hand
        elif hand_tag == Pickaxe.Wood.tag:
            return Pickaxe.Wood

    def move(self, keys, tiles):
        dx, dy = 0, 0

        # Horizontal movement
        if keys[pygame.K_a]:
            dx -= PLAYER_SPEED
        if keys[pygame.K_d]:
            dx += PLAYER_SPEED

        # Gravity
        self.vel_y += GRAVITY
        if self.vel_y > 10:
            self.vel_y = 10
        dy += self.vel_y

        # Jump
        if keys[pygame.K_SPACE] and self.on_ground:
            self.vel_y = JUMP_STRENGTH
            self.on_ground = False
            dy = self.vel_y  # make sure jump movement is applied immediately

        # -------------------
        # Horizontal collisions
        # -------------------
        self.rect.x += dx
        for tile_rect in tiles:
            if self.rect.colliderect(tile_rect):
                if dx > 0:  # moving right
                    self.rect.right = tile_rect.left
                elif dx < 0:  # moving left
                    self.rect.left = tile_rect.right

        # -------------------
        # Vertical collisions
        # -------------------
        self.rect.y += dy
        self.on_ground = False
        for tile_rect in tiles:
            if self.rect.colliderect(tile_rect):
                if dy > 0:  # falling
                    self.rect.bottom = tile_rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif dy < 0:  # jumping
                    self.rect.top = tile_rect.bottom
                    self.vel_y = 0

    def draw(self, surface, camera_x, camera_y):
        pygame.draw.rect(surface, PLAYER_COLOR,
                         (self.rect.x - camera_x,
                          self.rect.y - camera_y,
                          self.rect.width,
                          self.rect.height))

# -------------------------------------
# --- Nearby Tiles ---
# -------------------------------------
def get_nearby_tiles(world, player, buffer=3):
    start_x = max(0, (player.rect.left // TILE_SIZE) - buffer)
    end_x = min(WORLD_WIDTH, (player.rect.right // TILE_SIZE) + buffer + 1)
    start_y = max(0, (player.rect.top // TILE_SIZE) - buffer)
    end_y = min(len(world), (player.rect.bottom // TILE_SIZE) + buffer + 1)

    rects = []
    for y in range(start_y, end_y):
        for x in range(start_x, end_x):
            tile = world[y][x]
            if tile != 0:
                rects.append(pygame.Rect(x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE))
    return rects

# -------------------------------------
# --- Camera ---
# -------------------------------------
camera_x = 0
camera_y = 0

def smooth_camera_x(player, current_x):
    target = player.rect.centerx - SCREEN_WIDTH // 2
    target = max(0, min(target, WORLD_WIDTH * TILE_SIZE - SCREEN_WIDTH))
    return current_x + (target - current_x) * 0.15

def smooth_camera_y(player, current_y, world_height):
    target = player.rect.centery - SCREEN_HEIGHT // 2
    target = max(-250, min(target, world_height * TILE_SIZE - SCREEN_HEIGHT))
    return current_y + (target - current_y) * 0.15

# -------------------------------------
# --- Draw World ---
# -------------------------------------
def draw_world(surface, world, camera_x, camera_y):
    start_x = camera_x // TILE_SIZE
    end_x = (camera_x + SCREEN_WIDTH) // TILE_SIZE + 1
    start_y = camera_y // TILE_SIZE
    end_y = (camera_y + SCREEN_HEIGHT) // TILE_SIZE + 1

    start_x = max(0, start_x)
    end_x = min(WORLD_WIDTH, end_x)
    start_y = max(0, start_y)
    end_y = min(len(world), end_y)

    for y in range(int(start_y), int(end_y)):
        for x in range(int(start_x), int(end_x)):
            tile = world[y][x]
            if tile != 0:
                color = BLOCKS[tile]["color"]
                pygame.draw.rect(surface, color,
                                 (x*TILE_SIZE - camera_x,
                                  y*TILE_SIZE - camera_y,
                                  TILE_SIZE, TILE_SIZE))

# -------------------------------------
# --- Hotbar Variables ---
# -------------------------------------
selected_slot = "1"  # default selected slot (1-9)

# -------------------------------------
# --- Draw Hotbar ---
# -------------------------------------
def draw_hotbar(surface, player, selected_slot):
    for i, slot in player.inventory.items():
        x = 10 + (int(i)-1) * (TILE_SIZE + 5)
        y = SCREEN_HEIGHT - TILE_SIZE - 10
        # Highlight selected slot
        color = (255, 255, 0) if i == selected_slot else (200, 200, 200)
        pygame.draw.rect(surface, color, (x, y, TILE_SIZE, TILE_SIZE))
        # Draw item
        if slot["item"]:
            text = font.render(slot["item"], True, (0, 0, 0))
            surface.blit(text, (x+2, y+2))
            # Draw amount
            amount_text = font.render(str(slot["amount"]), True, (0, 0, 0))
            surface.blit(amount_text, (x + TILE_SIZE - 12, y + TILE_SIZE - 12))

    # Draw hand/pickaxe label
    hand_text = font.render(f"Hand: {player.hand.tag}", True, (255, 255, 255))
    surface.blit(hand_text, (SCREEN_WIDTH - 150, SCREEN_HEIGHT - 30))

# -------------------------------------
# --- Handle Inventory Input ---
# -------------------------------------
def handle_inventory_input(player, event):
    global selected_slot
    # Switch hotbar slots with number keys 1-9
    if event.type == pygame.KEYDOWN:
        if pygame.K_1 <= event.key <= pygame.K_9:
            selected_slot = str(event.key - pygame.K_0)

        elif event.key == pygame.K_q:
            slot = player.inventory[selected_slot]
            if slot["item"]:
                slot["item"] = None
                slot["amount"] = 0

# -------------------------------------
# --- Mouse Place Uses Selected Slot ---
# -------------------------------------
def place_selected_block(player, world, grid_x, grid_y):
    slot = player.inventory[selected_slot]
    if slot["item"] and grid_x < WORLD_WIDTH and grid_y < len(world):
        # For simplicity, assume item names correspond to block ids
        block_id = next((bid for bid, b in BLOCKS.items() if b["name"] == slot["item"]), None)
        if block_id:
            world[grid_y][grid_x] = block_id
            slot["amount"] -= 1
            if slot["amount"] <= 0:
                slot["item"] = None
                slot["amount"] = 0

# -------------------------------------
# --- Crafting Menu ---
# -------------------------------------
crafting_open = False
def draw_crafting_menu(surface, player):
    pygame.draw.rect(surface, (50, 50, 50), (SCREEN_WIDTH//2-100, SCREEN_HEIGHT//2-100, 200, 200))
    y = SCREEN_HEIGHT//2-90

    for recipe_name, recipe in RECIPES.items():
        # Check if player has enough ingredients
        can_craft = True
        for block_id, amount in recipe["ingredients"].items():
            total = sum(slot["amount"] for slot in player.inventory.values() if slot["item"] == BLOCKS[block_id]["name"])
            if total < amount:
                can_craft = False
                break

        # Color based on craftability
        color = (255, 255, 255) if can_craft else (255, 100, 100)
        text = font.render(recipe_name, True, color)
        surface.blit(text, (SCREEN_WIDTH//2-90, y))

        # Show requirements in slightly dim color
        req_text = ", ".join([f"{BLOCKS[bid]['name']} x{amt}" for bid, amt in recipe["ingredients"].items()])
        req_render = font.render(req_text, True, (200, 200, 200))
        surface.blit(req_render, (SCREEN_WIDTH//2-90, y + 15))

        y += 35

def craft_item(player, recipe_name):
    recipe = RECIPES[recipe_name]
    # Check ingredients
    can_craft = True
    for block_id, amount in recipe["ingredients"].items():
        total = sum(slot["amount"] for slot in player.inventory.values() if slot["item"] == BLOCKS[block_id]["name"])
        if total < amount:
            can_craft = False
            break
    if not can_craft: return

    # Remove ingredients
    for block_id, amount in recipe["ingredients"].items():
        remaining = amount
        for slot in player.inventory.values():
            if slot["item"] == BLOCKS[block_id]["name"]:
                if slot["amount"] >= remaining:
                    slot["amount"] -= remaining
                    if slot["amount"] == 0:
                        slot["item"] = None
                    break
                else:
                    remaining -= slot["amount"]
                    slot["item"] = None
                    slot["amount"] = 0

    # Give crafted item
    if "Pickaxe" in recipe_name:
        player.hand = getattr(Pickaxe, recipe["hand"])
    else:
        for slot in player.inventory.values():
            if slot["item"] is None:
                slot["item"] = recipe_name
                slot["amount"] = 1
                break

# -------------------------------------
# --- Main ---
# -------------------------------------
font = pygame.font.SysFont(None, 20)

if playerPos is None:
    player_x = SCREEN_WIDTH // 2
    player_y = (SCREEN_HEIGHT // TILE_SIZE - 15) * TILE_SIZE
else:
    player_x, player_y = playerPos

player = Player(player_x, player_y, hand, inventory)

while True:
    for event in pygame.event.get():
        handle_inventory_input(player, event)

        if event.type == pygame.QUIT:
            save(saveName, world, (player.rect.x, player.rect.y), player.hand.tag, player.inventory)
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_c:
                crafting_open = not crafting_open

        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            grid_x = int((mouse_x + camera_x) // TILE_SIZE)
            grid_y = int((mouse_y + camera_y) // TILE_SIZE)

            if 0 <= grid_x < WORLD_WIDTH and 0 <= grid_y < len(world):
                block_id = world[grid_y][grid_x]

                if event.button == 1:  # break
                    if block_id != 0 and BLOCKS[block_id]["hardness"] <= player.hand.power:
                        world[grid_y][grid_x] = 0
                        block_name = BLOCKS[block_id]["name"]

                        # First try to stack in hotbar
                        added = False
                        for slot in player.inventory.values():
                            if slot["item"] == block_name:
                                slot["amount"] += 1
                                added = True
                                break

                        # If not found, put in first empty slot
                        if not added:
                            for slot in player.inventory.values():
                                if slot["item"] is None:
                                    slot["item"] = block_name
                                    slot["amount"] = 1
                                    break

                elif event.button == 3: place_selected_block(player, world, grid_x, grid_y)

            # Crafting menu click
            if crafting_open:
                for i, (recipe_name, recipe) in enumerate(RECIPES.items()):
                    rx, ry = SCREEN_WIDTH//2-90, SCREEN_HEIGHT//2-90 + i*30
                    if rx <= mouse_x <= rx+180 and ry <= mouse_y <= ry+20:
                        craft_item(player, recipe_name)

    keys = pygame.key.get_pressed()
    tile_rects = get_nearby_tiles(world, player)
    player.move(keys, tile_rects)

    camera_x = smooth_camera_x(player, camera_x)
    camera_y = smooth_camera_y(player, camera_y, len(world))

    screen.fill(SKY)
    draw_world(screen, world, camera_x, camera_y)
    player.draw(screen, camera_x, camera_y)
    draw_hotbar(screen, player, selected_slot)
    if crafting_open: draw_crafting_menu(screen, player)

    pygame.display.flip()
    clock.tick(60)