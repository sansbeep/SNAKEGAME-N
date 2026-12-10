import pygame
import array
import math
init = pygame.init()
pygame.mixer.init()

import collections
import random
import sys

CELL_SIZE = 24
GRID_COLS = 25
GRID_ROWS = 25
HUD_HEIGHT = 36
WIDTH = GRID_COLS * CELL_SIZE
HEIGHT = GRID_ROWS * CELL_SIZE + HUD_HEIGHT

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()
FPS = 60

C_BG = (0, 0, 0)
C_GRID = (40, 40, 40)
C_HUD = (25, 25, 25)
C_SNAKE_HEAD = (0, 255, 0)
C_SNAKE_BODY = (0, 200, 0)
C_FOOD = (255, 0, 0)
C_TEXT = (255, 255, 255)

font = pygame.font.SysFont("consolas", 18, bold=True)
font_lg = pygame.font.SysFont("consolas", 28, bold=True)

def make_tone(frequency, duration, volume=0.35):
    sample_rate = 44100
    sample_count = int(sample_rate * duration)
    samples = array.array("h")
    for i in range(sample_count):
        envelope = 1 - (i / sample_count)
        sample = int(32767 * volume * envelope * math.sin(2 * math.pi * frequency * i / sample_rate))
        samples.append(sample)
    samples_bytes = samples.tobytes()
    return pygame.mixer.Sound(buffer=samples_bytes)

eat_sound = make_tone(750, 0.08)
move_sound = make_tone(220, 0.025, 0.12)
game_over_sound = make_tone(110, 0.45, 0.45)
pause_sound = make_tone(330, 0.12)

DIRS = {
    "UP": (0, -1),
    "DOWN": (0, 1),
    "LEFT": (-1, 0),
    "RIGHT": (1, 0)
}
OPPOSITE = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT"
}
SPEED_PRESETS = {
    "1": ("SLOW", 0.15),
    "2": ("MED", 0.095),
    "3": ("FAST", 0.06)
}

def spawn_food(snake):
    while True:
        pos = (random.randint(0, GRID_COLS - 1), random.randint(0, GRID_ROWS - 1))
        if pos not in snake:
            return pos

def new_game(speed_key="2"):
    cx, cy = GRID_COLS // 2, GRID_ROWS // 2
    snake = collections.deque([(cx, cy), (cx - 1, cy), (cx - 2, cy)])
    direction = "RIGHT"
    food = spawn_food(snake)
    speed_name, speed = SPEED_PRESETS[speed_key]
    return snake, direction, food, speed_name, speed

def queue_direction(current_dir, new_dir):
    if new_dir != OPPOSITE[current_dir]:
        return new_dir
    return current_dir

def step_snake(snake, direction, food):
    head_x, head_y = snake[0]
    dx, dy = DIRS[direction]
    new_head = (head_x + dx, head_y + dy)

    if not (0 <= new_head[0] < GRID_COLS and 0 <= new_head[1] < GRID_ROWS):
        return False, food 

    if new_head in snake:
        return False, food 

    snake.appendleft(new_head)

    if new_head == food:
        food = spawn_food(snake)
    else:
        snake.pop()  

    return True, food

def draw_game(snake, food, speed_name, score):
    screen.fill(C_BG)

    for x in range(GRID_COLS):
        pygame.draw.line(screen, C_GRID, (x * CELL_SIZE, 0), (x * CELL_SIZE, GRID_ROWS * CELL_SIZE))
    for y in range(GRID_ROWS):
        pygame.draw.line(screen, C_GRID, (0, y * CELL_SIZE), (GRID_COLS * CELL_SIZE, y * CELL_SIZE))

    for i, (x, y) in enumerate(snake):
        color = C_SNAKE_HEAD if i == 0 else C_SNAKE_BODY
        pygame.draw.rect(screen, color, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    fx, fy = food
    pygame.draw.rect(screen, C_FOOD, (fx * CELL_SIZE, fy * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    hud_rect = pygame.Rect(0, GRID_ROWS * CELL_SIZE, WIDTH, HUD_HEIGHT)
    pygame.draw.rect(screen, C_HUD, hud_rect)

    score_text = font.render(f"Score: {len(snake) - 3}", True, C_TEXT)
    speed_text = font.render(f"Speed: {speed_name}", True, C_TEXT)
    screen.blit(score_text, (10, GRID_ROWS * CELL_SIZE + 8))
    screen.blit(speed_text, (WIDTH - speed_text.get_width() - 10, GRID_ROWS * CELL_SIZE + 8))

def draw_overlay(title, prompt):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    title_text = font_lg.render(title, True, C_TEXT)
    prompt_text = font.render(prompt, True, C_TEXT)
    screen.blit(title_text, ((WIDTH - title_text.get_width()) // 2, HEIGHT // 2 - 40))
    screen.blit(prompt_text, ((WIDTH - prompt_text.get_width()) // 2, HEIGHT // 2 + 10))

def main():
    speed_key = "2"
    state = "menu"
    step_timer = 0
    snake, direction, food, speed_name, speed = new_game(speed_key) 

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.unicode in SPEED_PRESETS:
                    speed_key = event.unicode
                    speed_name, speed = SPEED_PRESETS[speed_key]
                if state == "menu":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        snake, direction, food, speed_name, speed = new_game(speed_key)
                        step_timer = 0
                        state = "playing"
                elif state == "playing":
                    if event.key == pygame.K_UP:
                        direction = queue_direction(direction, "UP")
                    elif event.key == pygame.K_DOWN:
                        direction = queue_direction(direction, "DOWN")
                    elif event.key == pygame.K_LEFT:
                        direction = queue_direction(direction, "LEFT")
                    elif event.key == pygame.K_RIGHT:
                        direction = queue_direction(direction, "RIGHT")
                    elif event.key == pygame.K_p:
                        state = "paused"
                        pause_sound.play()
                    elif event.key == pygame.K_r:
                        snake, direction, food, speed_name, speed = new_game(speed_key)
                        step_timer = 0
                elif state == "paused":
                    if event.key == pygame.K_p:
                        state = "playing"
                        pause_sound.play()
                    elif event.key == pygame.K_r:
                        snake, direction, food, speed_name, speed = new_game(speed_key)
                        step_timer = 0
                        state = "playing"
                elif state == "gameover":
                    if event.key == pygame.K_r:
                        snake, direction, food, speed_name, speed = new_game(speed_key)
                        step_timer = 0
                        state = "playing"
        if state == "playing":
            step_timer += dt
            if step_timer >= speed:
                step_timer -= speed
                previous_length = len(snake)
                alive, food = step_snake(snake, direction, food)
                if len(snake) > previous_length:
                    eat_sound.play()
                if not alive:
                    state = "gameover"
                    game_over_sound.play()
        score = len(snake) - 3
        draw_game(snake, food, speed_name, score)

        if state == "menu":
            title_text = font_lg.render("SNAKE GAME", True, C_TEXT)
            prompt_text = font.render("Press ENTER or SPACE to start", True, C_TEXT)
            speed_text = font.render("Press 1/2/3 to change speed (current: {})".format(speed_name), True, C_TEXT)
            screen.blit(title_text, ((WIDTH - title_text.get_width()) // 2, HEIGHT // 2 - 60))
            screen.blit(prompt_text, ((WIDTH - prompt_text.get_width()) // 2, HEIGHT // 2))
            screen.blit(speed_text, ((WIDTH - speed_text.get_width()) // 2, HEIGHT // 2 + 30))
        elif state == "paused":
            draw_overlay("PAUSED", "Press P to resume or R to restart")
        elif state == "gameover":
            draw_overlay("GAME OVER", "Press R to restart")

        pygame.display.flip()

if __name__ == "__main__":
    main()
