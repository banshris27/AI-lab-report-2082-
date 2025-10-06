import pygame
from pygame.locals import *
import time
import random
from datetime import datetime
import math

SIZE = 40
BACKGROUND_COLOR = (110, 110, 5)


class Apple:
    def __init__(self, parent_screen):
        self.parent_screen = parent_screen
        try:
            self.image = pygame.image.load("resources/apple.png").convert_alpha()
        except pygame.error:
            print("Warning: 'resources/apple.png' not found. Using a red square as placeholder.")
            self.image = pygame.Surface((SIZE, SIZE))
            self.image.fill((255, 0, 0))

        self.x = 120
        self.y = 120

        self.x_list = [320, 160, 680, 280, 400, 240, 960, 80, 40, 760, 720, 880, 400, 680, 480, 480, 520, 160, 760, 480, 720, 360, 960, 160, 80, 400, 760, 680, 760, 800]
        self.y_list = [560, 40, 440, 280, 240, 560, 80, 200, 240, 80, 80, 520, 720, 360, 680, 760, 680, 320, 80, 360, 720, 120, 280, 280, 320, 680, 320, 40, 520, 600]
        self.count = 0

    def draw(self):
        self.parent_screen.blit(self.image, (self.x, self.y))
        pygame.display.flip()

    def move(self):
        self.x = self.x_list[self.count]
        self.y = self.y_list[self.count]
        self.count = (self.count + 1) % len(self.x_list)


class Snake:
    def __init__(self, parent_screen):
        self.parent_screen = parent_screen
        try:
            self.image = pygame.image.load("resources/block.jpg").convert_alpha()
        except pygame.error:
            print("Warning: 'resources/block.jpg' not found. Using a green square as placeholder.")
            self.image = pygame.Surface((SIZE, SIZE))
            self.image.fill((0, 128, 0))

        self.direction = 'down'
        self.best_time = ""

        self.length = 1
        self.x = [40]
        self.y = [40]

    def move_left(self):
        if self.direction != 'right':
            self.direction = 'left'

    def move_right(self):
        if self.direction != 'left':
            self.direction = 'right'

    def move_up(self):
        if self.direction != 'down':
            self.direction = 'up'

    def move_down(self):
        if self.direction != 'up':
            self.direction = 'down'

    def walk(self):
        for i in range(self.length - 1, 0, -1):
            self.x[i] = self.x[i-1]
            self.y[i] = self.y[i-1]

        if self.direction == 'left':
            self.x[0] -= SIZE
        elif self.direction == 'right':
            self.x[0] += SIZE
        elif self.direction == 'up':
            self.y[0] -= SIZE
        elif self.direction == 'down':
            self.y[0] += SIZE

        self.draw()

    def draw(self):
        for i in range(self.length):
            self.parent_screen.blit(self.image, (self.x[i], self.y[i]))

    def increase_length(self):
        self.length += 1
        self.x.append(-1)
        self.y.append(-1)


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Codebasics Snake And Apple Game")

        pygame.mixer.init()
        self.play_background_music()

        self.surface = pygame.display.set_mode((1000, 800))
        self.surface.fill(BACKGROUND_COLOR)

        self.snake = Snake(self.surface)
        self.snake.draw()
        self.apple = Apple(self.surface)
        self.apple.draw()

        self.elapsed_time = ""

        self.game_speed = 0.15
        self.start_time = time.time()

    def play_background_music(self):
        try:
            pygame.mixer.music.load('resources/bg_music_1.mp3')
            pygame.mixer.music.play(-1, 0)
        except pygame.error:
            print("Warning: 'resources/bg_music_1.mp3' not found. Background music will not play.")

    def play_sound(self, sound_name):
        sound = None
        try:
            if sound_name == "crash":
                sound = pygame.mixer.Sound("resources/crash.mp3")
            elif sound_name == 'ding':
                sound = pygame.mixer.Sound("resources/ding.mp3")

            if sound:
                pygame.mixer.Sound.play(sound)
        except pygame.error:
            print(f"Warning: 'resources/{sound_name}.mp3' not found. Sound effect will not play.")

    def reset(self):
        self.snake = Snake(self.surface)
        self.apple = Apple(self.surface)
        self.elapsed_time = ""
        self.snake.best_time = ""
        self.start_time = time.time()
        self.game_speed = 0.15

    def is_collision(self, x1, y1, x2, y2):
        if x1 >= x2 and x1 < x2 + SIZE:
            if y1 >= y2 and y1 < y2 + SIZE:
                return True
        return False

    def self_collision(self):
        for i in range(3, self.snake.length):
            if self.is_collision(self.snake.x[0], self.snake.y[0], self.snake.x[i], self.snake.y[i]):
                return True
        return False

    def check_wall_collision(self):
        head_x, head_y = self.snake.x[0], self.snake.y[0]
        screen_width, screen_height = self.surface.get_width(), self.surface.get_height()

        if head_x < 0 or head_x >= screen_width:
            return True
        if head_y < 0 or head_y >= screen_height:
            return True
        return False

    def render_background(self):
        try:
            bg = pygame.image.load("resources/background.jpg").convert()
            self.surface.blit(bg, (0, 0))
        except pygame.error:
            print("Warning: 'resources/background.jpg' not found. Using solid background color.")
            self.surface.fill(BACKGROUND_COLOR)

    def play(self):
        self.render_background()
        self.snake.walk()
        self.apple.draw()
        self.display_score()
        self.display_time(False)
        pygame.display.flip()

        if self.is_collision(self.snake.x[0], self.snake.y[0], self.apple.x, self.apple.y):
            self.display_time(True)
            self.play_sound("ding")
            self.snake.increase_length()
            self.game_speed = (self.game_speed - 0.005) if (self.snake.length) % 5 == 0 and self.game_speed > 0.05 else self.game_speed
            self.apple.move()

        if self.self_collision():
            self.play_sound('crash')
            raise Exception("Collision Occurred")

        if self.check_wall_collision():
            self.play_sound('crash')
            raise Exception("Wall Collision!")

    def display_score(self):
        font = pygame.font.SysFont('arial', 30)
        score_text = font.render(f"Score: {self.snake.length - 1}", True, (200, 200, 200))
        self.surface.blit(score_text, (850, 10))

    def display_time(self, score_t=False):
        font = pygame.font.SysFont('arial', 30)
        elapsed_seconds = int(time.time() - self.start_time)
        minutes = elapsed_seconds // 60
        seconds = elapsed_seconds % 60
        time_string = f"{minutes:02d}:{seconds:02d}"
        self.elapsed_time = time_string

        if score_t:
            self.snake.best_time = time_string

        time_text = font.render(f"Time: {time_string}", True, (200, 200, 200))
        self.surface.blit(time_text, (10, 10))

    def show_game_over(self, message="Game Over!"):
        self.render_background()
        font = pygame.font.SysFont('arial', 30)

        line1 = font.render(f"Game is over! ", True, (255, 255, 255))
        self.surface.blit(line1, (200, 200))
        line1 = font.render(f"Your score = {self.snake.length - 1}", True, (255, 255, 255))
        self.surface.blit(line1, (250, 350))
        line1 = font.render(f"Last Apple Time = {self.snake.best_time}", True, (255, 255, 255))
        self.surface.blit(line1, (250, 400))
        line1 = font.render(f"Total Game Time = {self.elapsed_time}", True, (255, 255, 255))
        self.surface.blit(line1, (250, 450))
        line2 = font.render("To play again press Enter. To exit press Escape!", True, (255, 255, 255))
        self.surface.blit(line2, (200, 550))

        pygame.mixer.music.pause()
        pygame.display.flip()

    def _get_potential_head(self, current_direction):
        head_x, head_y = self.snake.x[0], self.snake.y[0]
        next_head_x, next_head_y = head_x, head_y

        if current_direction == 'left':
            next_head_x -= SIZE
        elif current_direction == 'right':
            next_head_x += SIZE
        elif current_direction == 'up':
            next_head_y -= SIZE
        elif current_direction == 'down':
            next_head_y += SIZE
        return next_head_x, next_head_y

    def _is_potential_move_colliding(self, next_head_x, next_head_y):
        screen_width, screen_height = self.surface.get_width(), self.surface.get_height()

        if not (0 <= next_head_x < screen_width and 0 <= next_head_y < screen_height):
            return True

        for i in range(self.snake.length):
            # If the snake is about to grow, the tail (self.snake.x[self.snake.length - 1]) won't move out.
            # If the new head position is on any existing body segment, it's a collision.
            # The only exception is if the length is increased, the *newly added* segment at the tail
            # (which is not yet rendered or physically part of the "old" body for collision purposes)
            # would be where the current tail *was*.
            # For accurate prediction, the agent needs to know that the tail moves out of the way
            # unless the snake just ate an apple. Since we're predicting *before* the play() call
            # which processes eating, we should consider the tail moving.
            
            # This simplified check considers collision with all current segments except the head (index 0)
            # and specifically excludes the tail (last segment) because it will move out of the way.
            if i == 0:  # Skip checking collision with itself (the head)
                continue
            if i == self.snake.length - 1: # The tail will move out of the way
                continue
            
            if self.is_collision(next_head_x, next_head_y, self.snake.x[i], self.snake.y[i]):
                return True
        return False

    def _calculate_distance(self, x1, y1, x2, y2):
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

    def _take_safe_move(self):
        preferred_directions = {
            'up': ['up', 'left', 'right'],
            'down': ['down', 'right', 'left'],
            'left': ['left', 'down', 'up'],
            'right': ['right', 'up', 'down'],
        }

        directions_to_try = preferred_directions.get(self.snake.direction, ['up', 'down', 'left', 'right'])

        for d in directions_to_try:
            potential_head_x, potential_head_y = self._get_potential_head(d)
            # Ensure no immediate U-turn is attempted for a safe move
            is_u_turn = False
            if (d == 'up' and self.snake.direction == 'down') or \
               (d == 'down' and self.snake.direction == 'up') or \
               (d == 'left' and self.snake.direction == 'right') or \
               (d == 'right' and self.snake.direction == 'left'):
                is_u_turn = True

            if not self._is_potential_move_colliding(potential_head_x, potential_head_y) and not is_u_turn:
                if d == 'left':
                    self.snake.move_left()
                elif d == 'right':
                    self.snake.move_right()
                elif d == 'up':
                    self.snake.move_up()
                elif d == 'down':
                    self.snake.move_down()
                return

        print("Agent is trapped! No safe move found, game will end.")


    def basic_goal_agent(self):
        head_x, head_y = self.snake.x[0], self.snake.y[0]
        apple_x, apple_y = self.apple.x, self.apple.y

        target_direction = None

        if head_x < apple_x:
            target_direction = 'right'
        elif head_x > apple_x:
            target_direction = 'left'
        elif head_y < apple_y:
            target_direction = 'down'
        elif head_y > apple_y:
            target_direction = 'up'

        moved = False
        if target_direction:
            potential_head_x, potential_head_y = self._get_potential_head(target_direction)
            
            is_u_turn = False
            if (target_direction == 'up' and self.snake.direction == 'down') or \
               (target_direction == 'down' and self.snake.direction == 'up') or \
               (target_direction == 'left' and self.snake.direction == 'right') or \
               (target_direction == 'right' and self.snake.direction == 'left'):
                is_u_turn = True

            if not self._is_potential_move_colliding(potential_head_x, potential_head_y) and not is_u_turn:
                if target_direction == 'left':
                    self.snake.move_left()
                elif target_direction == 'right':
                    self.snake.move_right()
                elif target_direction == 'up':
                    self.snake.move_up()
                elif target_direction == 'down':
                    self.snake.move_down()
                moved = True

        if not moved:
            self._take_safe_move()


    def run(self):
        running = True
        pause = False

        while running:
            for event in pygame.event.get():
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        running = False

                    if event.key == K_RETURN:
                        pygame.mixer.music.unpause()
                        if pause == True:
                            self.start_time = time.time()
                        pause = False
                        self.reset()

                elif event.type == QUIT:
                    running = False

            if not pause:
                self.basic_goal_agent()
            
            try:
                if not pause:
                    self.play()
            except Exception as e:
                self.show_game_over(str(e))
                pause = True

            time.sleep(self.game_speed)


if __name__ == '__main__':
    game = Game()
    game.run()