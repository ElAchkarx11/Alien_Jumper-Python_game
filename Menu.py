import pgzrun
from pgzero.actor import Actor
import random

# ====== VARIABLES =======#

# Screen Width and Height of the map
WIDTH = 600
HEIGHT = 600

# Gravity of the game
GRAVITY = 2

# Score of the game
score = 0
final_score = [0]

# Define Ground and Obstacles
ground = Rect((0, 550), (WIDTH, 50))# type: ignore

block_ground = []
paredes = []

#cross configuration
cross = Actor('cross')

# Player Configuration
player = Actor('player_idle')
player.pos = 100, 56

player_is_moving = False
player_speed = 5
jump_force = 40

vel_y = 0

#Obstacles 
wall_speed = 4
ground_speed = 4

# Flags
#Player
is_jumping = False

#config
game_state = 'menu'  # Define the state of the game, can be 'Playing' or 'Game Over'

#buttons
start_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 60), (200, 30))# type: ignore
sound_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 120), (200, 30))# type: ignore
exit_button = Rect((WIDTH // 2 - 100, HEIGHT // 2 + 180), (200, 30))# type: ignore


# ===== FUNCTIONS ===== #

    # === SETS ===#
def set_player_sprite():
    global player_is_moving
    # (Aqui você pode implementar animações depois)

# Function to set the Score and Final Score
def set_score(score, final_score):
    #Score define
    final_score.append(score)
    
def set_game_over():
    global game_state
    sounds.sfx_hurt.play()# type: ignore
    set_score(score, final_score)
    for parede in paredes:           # parede é uma lista de blocos
        for bloco in parede:         # bloco é um Actor
            bloco.left = WIDTH + 100
    game_state = "game_over"

def set_menu():
    screen.draw.text("Alien Jumper", center=(WIDTH // 2, 150), fontsize=80, color="white")# type: ignore
    screen.draw.filled_rect(start_button, (0, 128, 255))# type: ignore
    screen.draw.text("PLAY", center=start_button.center, fontsize=40, color="white")# type: ignore
    
    screen.draw.filled_rect(sound_button, (0, 128, 255))# type: ignore
    screen.draw.text("SOUND", center=sound_button.center, fontsize=40, color="white")# type: ignore
    
    screen.draw.filled_rect(exit_button, (0, 128, 255))# type: ignore
    screen.draw.text("EXIT", center=exit_button.center, fontsize=40, color="white")# type: ignore

def set_volume():
    music.set_volume(0.03)
    sounds.sfx_coin.set_volume(0.07)
    sounds.sfx_hurt.set_volume(0.07)
    sounds.sfx_jump.set_volume(0.07)

def set_pause():
    pass

def set_music_background():
    music.play('music_fast.ogg')

def set_ground():
    for block in block_ground:
        block.draw()
    

    # === HANDLERS === #
def criar_parede():
    """Cria uma parede com altura aleatória, feita de blocos."""
    altura_em_blocos = random.randint(1, 3)  # 2 a 5 blocos de altura
    parede = []

    for i in range(altura_em_blocos):
        bloco = Actor("block_wall")  # sprite do bloco da parede
        bloco.left = WIDTH
        bloco.bottom = HEIGHT - (i * 64) - 50
        parede.append(bloco)

    return parede

# Inicia com uma parede
paredes.append(criar_parede())

def handle_obstacles():
    global score, wall_speed, paredes

    for parede in paredes:
        for bloco in parede:
            bloco.x -= wall_speed

    # Verifica se a primeira parede saiu da tela
    primeira = paredes[0]
    if all(bloco.right < 0 for bloco in primeira):
        paredes.pop(0)  # remove a antiga
        paredes.append(criar_parede())  # adiciona nova
        score += 1
        sounds.sfx_coin.play()

    if score > 10:
        wall_speed = 6

def handle_jump():
    global vel_y, is_jumping

    # Aplica pulo só se estiver no chão
    if keyboard.SPACE and not is_jumping:# type: ignore
        
        sounds.sfx_jump.play()# type: ignore
        vel_y = -jump_force
        is_jumping = True

def handle_gravity_and_check_collision():
    global vel_y, is_jumping

    vel_y += GRAVITY
    player.y += vel_y

    # Clean when ultrapass the ground
    if vel_y > 0 and player.bottom >= ground.top:
        player.bottom = ground.top
        vel_y = 0
        is_jumping = False

def handle_check_collision():
    for parede in paredes:       # parede é lista de blocos (Actors)
        for bloco in parede:     # bloco é um Actor
            if player.colliderect(bloco):
                set_game_over()
               
                

def handle_player_movement():
    global player_is_moving
    global player_speed

    if keyboard.a:# type: ignore
        player.x -= player_speed
        player_is_moving = True
    elif keyboard.d:# type: ignore
        player.x += player_speed
        player_is_moving = True
    else:
        player_is_moving = False
    
    player.x = max(0 + player.width // 2, min(WIDTH - player.width // 2, player.x))

def handle_restart_game():
    global game_state, player, score
    game_state = "playing"
    player.pos = 100, 56
    score = 0
    for parede in paredes:           # parede é uma lista de blocos
        for bloco in parede:         # bloco é um Actor
            bloco.left = WIDTH + 100
def handle_show_score():
    global final_score, score
    maior_score = max(final_score)
    
    screen.draw.text("Game Over! Press Enter to Restart", center=(WIDTH // 2, HEIGHT // 2), fontsize=40, color="red")# type: ignore
    screen.draw.text(f"Score: {score}", center=(WIDTH // 2, HEIGHT // 2 + 40), fontsize=40, color="red")# type: ignore
    screen.draw.text(f"Melhor Score: {maior_score}", center=(WIDTH // 2, HEIGHT // 2 + 60), fontsize=40, color="red")# type: ignore

# ===== CLICK EVENTS ===== #

def on_mouse_down(pos):
    global game_state
    if(game_state == "menu"):
        if start_button.collidepoint(pos):
            game_state = "playing"
        #if sound_button.collidepoint(pos):
            #sounds.effects.stop()
        if exit_button.collidepoint(pos):
            exit()

# ===== INITS =====#
# Cria blocos de chão suficientes para cobrir a tela (mais 1 extra)
def init_ground():
    for x in range(0, WIDTH + 64, 64):
        block = Actor('block_ground')
        block.bottom = HEIGHT + 10
        block.left = x
        block_ground.append(block)

# Move os blocks e reposiciona os que saíram da tela
def handle_ground_animation():
    for block in block_ground:
        block.x -= ground_speed

    for block in block_ground:
        if block.right < 0:
            block.left = max(b.right for b in block_ground)

def on_mouse_move(pos):
    cross.pos = pos

init_ground()
set_volume()
set_music_background()

# Draw
def draw():
    screen.clear()    
    screen.fill((135, 206, 235))  # Cor do céu # type: ignore
    for parede in paredes:
        for bloco in parede:
            bloco.draw()
    screen.draw.text(f"Score: {score}", (10, 10), fontsize=40, color="white")
    if game_state == "menu":
       set_menu() 
    elif game_state == "playing":
        player.draw()
        
        set_ground()
    elif game_state == "game_over":
        handle_show_score()
        if keyboard.RETURN:# type: ignore
            handle_restart_game() 
    cross.draw()
    
# Update
def update():
    if game_state == "playing":
        handle_ground_animation()
        handle_player_movement()
        handle_jump()
        handle_gravity_and_check_collision()
        set_player_sprite()
        handle_obstacles()
        handle_check_collision()
    else:
        if keyboard.RETURN: # type: ignore
            handle_restart_game() 

pgzrun.go()