import pgzrun
from pgzero.actor import Actor
import random

# ====== VARIABLES =======#

# Screen dimensions
WIDTH = 600
HEIGHT = 600

# Gravity constant
GRAVITY = 2

# Score management
score = 0
final_scores = [0]

# Ground and obstacles
ground = Rect((0, 550), (WIDTH, 50))  # type: ignore

block_ground = []
walls = []
wall_Score = 1
# Crosshair configuration
crosshair = Actor('cross')

# Player configuration
player = Actor('player_idle')
player.pos = 100, 56

player_frames = ['player_walk_a', 'player_walk_b']
player_frame_index = 0
player_animation_timer = 0

player_is_moving = False
player_speed = 5
jump_force = 40

vertical_velocity = 0

# Enemy (Fly)
enemy_fly = Actor('enemy_fly_1')
enemy_fly_type = "fly"
enemy_fly_frames = ['enemy_fly_1', 'enemy_fly_2', 'enemy_fly_3']
enemy_fly_frame_index = 0
enemy_fly_animation_timer = 0
fly_Score = 2

# Enemy (Slime)
enemy_slime = Actor('enemy_slime_1')
enemy_slime_type = "slime"
enemy_slime_frames = ['enemy_slime_1', 'enemy_slime_2']
enemy_slime_frame_index = 0
enemy_slime_animation_timer = 0
slime_Score = 2

# Obstacle configuration
wall_speed = 4
ground_speed = 4

# Flags
is_jumping = False

# Game configuration
game_state = 'menu'  # Can be 'menu', 'playing', or 'game_over'
sound_fx = True

# Buttons
start_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 60), (200, 30))  # type: ignore
sound_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 120), (200, 30))  # type: ignore
exit_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 180), (200, 30))  # type: ignore

# ===== FUNCTIONS ===== #

def update_player_sprite():
    global player_frame_index, player_animation_timer
    player_animation_timer += 1
    if player_animation_timer >= 10:
        player_animation_timer = 0
        player_frame_index = (player_frame_index + 1) % len(player_frames)
        player.image = player_frames[player_frame_index]
    if is_jumping:
        player.image = "player_jump"

def update_enemy_fly_sprite():
    global enemy_fly_frame_index, enemy_fly_animation_timer
    enemy_fly_animation_timer += 1
    if enemy_fly_animation_timer >= 10:
        enemy_fly_animation_timer = 0
        enemy_fly_frame_index = (enemy_fly_frame_index + 1) % len(enemy_fly_frames)
        enemy_fly.image = enemy_fly_frames[enemy_fly_frame_index]
        
def update_enemy_slime_sprite():
    global enemy_slime_frame_index, enemy_slime_animation_timer
    enemy_slime_animation_timer += 1
    if enemy_slime_animation_timer >= 10:
        enemy_slime_animation_timer = 0
        enemy_slime_frame_index = (enemy_slime_frame_index + 1) % len(enemy_slime_frames)
        enemy_slime.image = enemy_slime_frames[enemy_slime_frame_index]

def update_enemy_position(enemy_type):
    if enemy_type == "fly":
        enemy_fly.pos = (WIDTH + random.randint(200, 600), 200)
        print(f"Fly pos: {enemy_fly.pos}")
        
    if enemy_type == "slime":
        enemy_slime.pos = (WIDTH + random.randint(50, 600), 520)
        print(f"slime pos: {enemy_slime.pos}")
        
def save_score():
    final_scores.append(score)

def trigger_game_over():
    global game_state
    sounds.sfx_hurt.play()  # type: ignore
    save_score()
    for wall in walls:
        for block in wall:
            block.left = WIDTH + 100
    game_state = "game_over"

def draw_menu():
    screen.draw.text("Alien Jumper", center=(WIDTH // 2, 150), fontsize=80, color="white")  # type: ignore
    screen.draw.filled_rect(start_button, (0, 128, 255))  # type: ignore
    screen.draw.text("PLAY", center=start_button.center, fontsize=40, color="white")  # type: ignore
    screen.draw.filled_rect(sound_button, (0, 128, 255))  # type: ignore
    screen.draw.text("SOUND", center=sound_button.center, fontsize=40, color="white")  # type: ignore
    screen.draw.filled_rect(exit_button, (0, 128, 255))  # type: ignore
    screen.draw.text("EXIT", center=exit_button.center, fontsize=40, color="white")  # type: ignore


def set_volume():
    if sound_fx:
        music.set_volume(0.03)
        sounds.sfx_coin.set_volume(0.07)
        sounds.sfx_hurt.set_volume(0.07)
        sounds.sfx_jump.set_volume(0.07)
    else:
        music.set_volume(0.0)
        sounds.sfx_coin.set_volume(0.0)
        sounds.sfx_hurt.set_volume(0.0)
        sounds.sfx_jump.set_volume(0.0)

def play_background_music():
    music.play('music_fast.ogg')

def draw_ground():
    for block in block_ground:
        block.draw()

def create_wall():
    height_blocks = random.randint(1, 3)
    wall = []
    for i in range(height_blocks):
        block = Actor("block_wall")
        block.left = WIDTH
        block.bottom = HEIGHT - (i * 64) - 50
        wall.append(block)
    return wall
walls.append(create_wall())

def update_obstacles():
    global score, wall_speed
    for wall in walls:
        for block in wall:
            block.x -= wall_speed

    first_wall = walls[0]
    if all(block.right < 0 for block in first_wall):
        walls.pop(0)
        walls.append(create_wall())
        addScore(wall_Score)
        sounds.sfx_coin.play()

    if score > 10:
        wall_speed = 6
        ground_speed = 6

def update_enemy_fly():
    speed = 2

    enemy_fly.x -= speed
    enemy_fly.y = ground.y - 200

def update_enemy_slime():
    speed = 2
    enemy_slime.x -= speed

def handle_jump():
    global vertical_velocity, is_jumping
    if keyboard.SPACE and not is_jumping:  # type: ignore
        sounds.sfx_jump.play()  # type: ignore
        vertical_velocity = -jump_force
        is_jumping = True

def apply_gravity_and_check_ground():
    global vertical_velocity, is_jumping
    vertical_velocity += GRAVITY
    player.y += vertical_velocity
    if vertical_velocity > 0 and player.bottom >= ground.top:
        player.bottom = ground.top
        vertical_velocity = 0
        is_jumping = False

def check_collisions():
    for wall in walls:
        for block in wall:
            if player.colliderect(block):
                trigger_game_over()
         # Colisão com slime
    if player.colliderect(enemy_slime):
        trigger_game_over()

    # Colisão com fly
    if player.colliderect(enemy_fly):
        trigger_game_over()

def handle_player_movement():
    global player_is_moving
    if keyboard.a:  # type: ignore
        player.x -= player_speed
        player_is_moving = True
    elif keyboard.d:  # type: ignore
        player.x += player_speed
        player_is_moving = True
    else:
        player_is_moving = False

    player.x = max(player.width // 2, min(WIDTH - player.width // 2, player.x))

def restart_game():
    global game_state, score
    game_state = "playing"
    player.pos = 100, 56
    score = 0
    update_enemy_position(enemy_fly_type)
    update_enemy_position(enemy_slime_type)
    for wall in walls:
        for block in wall:
            block.left = WIDTH + 100

def addScore(score_value):
    global score
    score += score_value

def show_score():
    best_score = max(final_scores)
    screen.draw.text("Game Over! Press Enter to Restart", center=(WIDTH // 2, HEIGHT // 2), fontsize=40, color="red")  # type: ignore
    screen.draw.text(f"Score: {score}", center=(WIDTH // 2, HEIGHT // 2 + 40), fontsize=40, color="red")  # type: ignore
    screen.draw.text(f"Best Score: {best_score}", center=(WIDTH // 2, HEIGHT // 2 + 80), fontsize=40, color="red")  # type: ignore

# ===== MOUSE EVENTS ===== #

def on_mouse_down(pos):
    global game_state, sound_fx
    if game_state == "menu":
        if start_button.collidepoint(pos):
            game_state = "playing"
            update_enemy_position(enemy_fly_type)
            update_enemy_position(enemy_slime_type)
        if sound_button.collidepoint(pos):
            sound_fx = not sound_fx
        if exit_button.collidepoint(pos):
            exit()
    elif game_state == "playing":
        if enemy_fly.collidepoint(pos):
            addScore(fly_Score)
            update_enemy_position(enemy_fly_type)
        if enemy_slime.collidepoint(pos):
            addScore(slime_Score)
            update_enemy_position(enemy_slime_type)

# ===== INITIALIZATION ===== #

def init_ground():
    for x in range(0, WIDTH + 64, 64):
        block = Actor('block_ground')
        block.bottom = HEIGHT + 10
        block.left = x
        block_ground.append(block)

def handle_ground_animation():
    for block in block_ground:
        block.x -= ground_speed

    for block in block_ground:
        if block.right < 0:
            block.left = max(b.right for b in block_ground)

def on_mouse_move(pos):
    crosshair.pos = pos

init_ground()
play_background_music()

def draw():
    screen.clear()
    screen.fill((135, 206, 235))  # Sky blue # type: ignore
    for wall in walls:
        for block in wall:
            block.draw()
    screen.draw.text(f"Score: {score}", (10, 10), fontsize=40, color="white")
    if game_state == "menu":
        draw_menu()
    elif game_state == "playing":
        player.draw()
        enemy_fly.draw()
        enemy_slime.draw()
        draw_ground()
    elif game_state == "game_over":
        show_score()
        if keyboard.RETURN:  # type: ignore
            restart_game()
    crosshair.draw()

def update():
    set_volume()
    if game_state == "playing":
        handle_ground_animation()
        handle_player_movement()
        handle_jump()
        update_enemy_slime()
        update_enemy_fly()
        
        apply_gravity_and_check_ground()
        update_player_sprite()
        update_enemy_fly_sprite()
        update_enemy_slime_sprite()
        update_obstacles()
        check_collisions()
    elif keyboard.RETURN:  # type: ignore
        restart_game()

pgzrun.go()