#libraries and modules
import pgzrun
from pgzero.actor import Actor
import random

# ====== VARIABLES =======#
WIDTH = 600
HEIGHT = 600
GRAVITY = 2
score = 0
final_scores = [0]
ground = Rect((0, 550), (WIDTH, 50))  
block_ground = []
walls = []
wall_Score = 1
crosshair = Actor('cross')
ground_speed = 4
wall_speed = 4
fly_Score = 2
slime_Score = 2
game_state = 'menu'
sound_fx = True

#Rects for buttons
start_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 60), (200, 30))  
sound_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 120), (200, 30))  
exit_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 180), (200, 30))

back_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 180), (200, 30))
resume_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 120), (200, 30))    

# ===== CLASSES ===== #
# Player Class
class Player:
    def __init__(self, image, pos):
        self.actor = Actor(image)
        self.actor.pos = pos
        self.frames = ['player_walk_a', 'player_walk_b']
        self.frame_index = 0
        self.animation_timer = 0
        self.speed = 10
        self.jump_force = 40
        self.vertical_velocity = 0
        self.is_jumping = False
        self.is_moving = False

    def update_sprite(self):
        self.animation_timer += 1
        if self.is_jumping:
            self.actor.image = "player_jump"
        elif self.is_moving:
            if self.animation_timer >= 10:
                self.animation_timer = 0
                self.frame_index = (self.frame_index + 1) % len(self.frames)
                self.actor.image = self.frames[self.frame_index]
        else:
            self.actor.image = "player_idle"

    def jump(self):
        if keyboard.SPACE and not self.is_jumping:  
            sounds.sfx_jump.play()  
            self.vertical_velocity = -self.jump_force
            self.is_jumping = True

    def apply_gravity(self, ground_top):
        self.vertical_velocity += GRAVITY
        self.actor.y += self.vertical_velocity
        if self.vertical_velocity > 0 and self.actor.bottom >= ground_top:
            self.actor.bottom = ground_top
            self.vertical_velocity = 0
            self.is_jumping = False

    def move(self):
        self.is_moving = False
        self.actor.x -= ground_speed
        if keyboard.a:  
            self.actor.x -= self.speed
            self.is_moving = True
        elif keyboard.d:  
            self.actor.x += self.speed
            self.is_moving = True
        self.actor.x = max(self.actor.width // 2, \
                           min(WIDTH - self.actor.width // 2, self.actor.x))

    def draw(self):
        self.actor.draw()

    def colliderect(self, other):
        return self.actor\
            .colliderect(other.actor if isinstance(other, Enemy) else other)

    def reset_position(self):
        self.actor.pos = (100, 56)

#Enemy Class
class Enemy:
    def __init__(self, frames, pos, y_fixed=False):
        self.frames = frames
        self.frame_index = 0
        self.animation_timer = 0
        self.speed = 3
        self.actor = Actor(frames[0])
        self.actor.pos = pos
        self.y_fixed = y_fixed

    def update_sprite(self):
        self.animation_timer += 1
        if self.animation_timer >= 10:
            self.animation_timer = 0
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.actor.image = self.frames[self.frame_index]

    def update_position(self, fixed_y=None):
        self.actor.x -= self.speed
        if self.y_fixed and fixed_y is not None:
            self.actor.y = fixed_y

    def reposition(self, y_value):
        self.actor.pos = (WIDTH + random.randint(200, 600), y_value)

    def draw(self):
        self.actor.draw()

    def colliderect(self, player):
        return self.actor.colliderect(player.actor)

# ===== INSTANCES ===== #

player = Player('player_idle', (100, 56))
enemy_fly = Enemy(['enemy_fly_1', 'enemy_fly_2', 'enemy_fly_3'], \
                  (WIDTH + 200, 200), y_fixed=True)
enemy_slime = Enemy(['enemy_slime_1', 'enemy_slime_2'], (WIDTH + 100, 520))

# ===== FUNCTIONS ===== #
# Defines the sound volume of the game
def set_volume():
    if sound_fx:
        music.set_volume(0.03)
        sounds.sfx_coin.set_volume(0.07)
        sounds.sfx_hurt.set_volume(0.07)
        sounds.sfx_jump.set_volume(0.07)
        sounds.sfx_disappear.set_volume(0.07)
        sounds.sfx_select.set_volume(0.07)
    else:
        music.set_volume(0.0)
        sounds.sfx_coin.set_volume(0.0)
        sounds.sfx_hurt.set_volume(0.0)
        sounds.sfx_jump.set_volume(0.0)
        sounds.sfx_disappear.set_volume(0.0)
        sounds.sfx_select.set_volume(0.0)

def play_background_music():
    music.play('music_fast.ogg')

def draw_menu():
    screen.draw.text("Alien Jumper", center=(WIDTH // 2, 150), \
                     fontsize=80, color="white")  
    screen.draw.filled_rect(start_button, (0, 128, 255))  
    screen.draw.text("PLAY", center=start_button.center, \
                     fontsize=40, color="white")  
    screen.draw.filled_rect(sound_button, (0, 128, 255))  
    screen.draw.text("SOUND", center=sound_button.center, \
                     fontsize=40, color="white")  
    screen.draw.filled_rect(exit_button, (0, 128, 255))  
    screen.draw.text("EXIT", center=exit_button.center, \
                     fontsize=40, color="white")  

def create_wall():
    height_blocks = random.randint(1, 3)
    wall = []
    for i in range(height_blocks):
        block = Actor("block_wall")
        block.left = WIDTH
        block.bottom = HEIGHT - (i * 64) - 50
        wall.append(block)
    return wall

def update_obstacles():
    global score, wall_speed, ground_speed
    for wall in walls:
        for block in wall:
            block.x -= wall_speed

    first_wall = walls[0]
    if all(block.right < 0 for block in first_wall):
        walls.pop(0)
        walls.append(create_wall())
        add_score(wall_Score)
        sounds.sfx_coin.play()

    if score > 10:
        wall_speed = 6
        ground_speed = 6
#Check collision with the walls and the enemies
def check_collisions():
    for wall in walls:
        for block in wall:
            if player.colliderect(block):
                trigger_game_over()
    if player.colliderect(enemy_slime) or player.colliderect(enemy_fly):
        trigger_game_over()
#Pull the GameOver screen
def trigger_game_over():
    global game_state
    sounds.sfx_hurt.play()
    save_score()
    for wall in walls:
        for block in wall:
            block.left = WIDTH + 100
    game_state = "game_over"

def save_score():
    final_scores.append(score)

def restart_game():
    global game_state, score
    game_state = "playing"
    player.reset_position()
    score = 0
    enemy_fly.reposition(200)
    enemy_slime.reposition(520)
    for wall in walls:
        for block in wall:
            block.left = WIDTH + 100

def add_score(score_value): #
    global score
    score += score_value

def show_score():
    best_score = max(final_scores)
    screen.draw.text("Game Over", \
                     center=(WIDTH // 2, HEIGHT // 2 - 30), fontsize=80, color="red")  
    screen.draw.text(f"Score: {score}", \
                     center=(WIDTH // 2, HEIGHT // 2 + 40), fontsize=40, color="red")  
    screen.draw.text(f"Best Score: {best_score}", \
                     center=(WIDTH // 2, HEIGHT // 2 + 80), fontsize=40, color="red")
    screen.draw.filled_rect(resume_button, (0, 128, 255))  
    screen.draw.text("PLAY AGAIN", center=resume_button.center, \
                     fontsize=40, color="white") 
    screen.draw.filled_rect(back_button, (0, 128, 255))  
    screen.draw.text("MENU", center=back_button.center, \
                     fontsize=40, color="white")  
# Start the blocks int the right place with the right amount
def init_ground():
    for x in range(0, WIDTH + 64, 64):
        block = Actor('block_ground')
        block.bottom = HEIGHT + 10
        block.left = x
        block_ground.append(block)

def draw_ground():
    for block in block_ground:
        block.draw()

def handle_ground_animation():
    for block in block_ground:
        block.x -= ground_speed
    for block in block_ground:
        if block.right < 0:
            block.left = max(b.right for b in block_ground)
#Functions that use a click of the mouse 
def on_mouse_down(pos):
    global game_state, sound_fx
    if game_state == "menu":
        if start_button.collidepoint(pos):
            sounds.sfx_select.play()
            game_state = "playing"
            enemy_fly.reposition(200)
            enemy_slime.reposition(520)
        elif sound_button.collidepoint(pos):
            sounds.sfx_select.play()
            sound_fx = not sound_fx
        elif exit_button.collidepoint(pos):
            sounds.sfx_select.play()
            exit()
    elif game_state == "playing":
        if enemy_fly.actor.collidepoint(pos):
            add_score(fly_Score)
            sounds.sfx_disappear.play()
            enemy_fly.reposition(200)
        if enemy_slime.actor.collidepoint(pos):
            add_score(slime_Score)
            sounds.sfx_disappear.play()
            enemy_slime.reposition(520)
    elif game_state == "game_over":
        if back_button.collidepoint(pos):
            sounds.sfx_select.play()
            game_state = "menu"
        if resume_button.collidepoint(pos):
            sounds.sfx_select.play()
            restart_game()
#Change the direction of the actor crosshair, tha represents the shooting part of the game
def on_mouse_move(pos):
    crosshair.pos = pos

# ===== INIT GAME ===== #

init_ground()
walls.append(create_wall())
play_background_music()

# ===== DRAW & UPDATE ===== #

def draw():
    screen.clear()
    screen.fill((135, 206, 235)) 
    for wall in walls:
        for block in wall:
            block.draw()
    if game_state == "menu":
        draw_menu()
    elif game_state == "playing":
        screen.draw.text(f"Score: {score}", (10, 10), fontsize=40, color="white")
        player.draw()
        enemy_fly.draw()
        enemy_slime.draw()
        draw_ground()
    elif game_state == "game_over":
        show_score()
    crosshair.draw()

def update():
    set_volume()
    if game_state == "playing":
        handle_ground_animation()
        player.move()
        player.jump()
        player.apply_gravity(ground.top)
        player.update_sprite()
        enemy_fly.update_sprite()
        enemy_fly.update_position(ground.y - 200)
        enemy_slime.update_sprite()
        enemy_slime.update_position()
        update_obstacles()
        check_collisions()
pgzrun.go()
