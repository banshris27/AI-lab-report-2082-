import pygame
from pygame.locals import *
import time
import random
import math
from collections import deque
import heapq # For A* priority queue

# --- Game Configuration Constants ---
SIZE = 40
BACKGROUND_COLOR = (110, 110, 5)
TURN_PENALTY = 1.5 # Cost added for each turn. Tune this value:
                   # 0 = A* behaves like BFS (shortest path in steps)
                   # Small positive (0.1-0.5) = slight preference for straightness
                   # Larger positive (1.0+) = strong preference for straightness, might take longer paths

class Apple:
    def __init__(self, parent_screen):
        self.parent_screen = parent_screen
        try:
            self.image = pygame.image.load("resources/apple.png").convert_alpha()
        except pygame.error:
            print("Warning: 'resources/apple.png' not found. Using a red square as placeholder.")
            self.image = pygame.Surface((SIZE, SIZE))
            self.image.fill((255, 0, 0))

        self.x = 0
        self.y = 0

    def draw(self):
        self.parent_screen.blit(self.image, (self.x, self.y))
        pygame.display.flip()

    def move(self):
        screen_width, screen_height = self.parent_screen.get_width(), self.parent_screen.get_height()
        max_x_grid = (screen_width // SIZE) - 1
        max_y_grid = (screen_height // SIZE) - 1

        self.x = random.randint(0, max_x_grid) * SIZE
        self.y = random.randint(0, max_y_grid) * SIZE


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
        self.length +=1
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

        self.elapsed_time = ""
        self.game_speed = 0.08 # You can tune this
        self.start_time = time.time()
        self.reset()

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
        while self.is_collision_with_snake_body(self.apple.x, self.apple.y):
            self.apple.move()

        self.elapsed_time = ""
        self.snake.best_time = ""
        self.start_time = time.time()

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

    def check_wall_collision(self, x, y):
        screen_width, screen_height = self.surface.get_width(), self.surface.get_height()
        if x < 0 or x >= screen_width:
            return True
        if y < 0 or y >= screen_height:
            return True
        return False

    def is_collision_with_snake_body(self, x, y):
        for i in range(self.snake.length):
            if self.is_collision(x, y, self.snake.x[i], self.snake.y[i]):
                return True
        return False

    def render_background(self):
        try:
            bg = pygame.image.load("resources/background.jpg").convert()
            bg = pygame.transform.scale(bg, (self.surface.get_width(), self.surface.get_height()))
            self.surface.blit(bg, (0,0))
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
            self.game_speed = max(0.05, self.game_speed - 0.005)
            self.apple.move()
            while self.is_collision_with_snake_body(self.apple.x, self.apple.y):
                self.apple.move()

        if self.self_collision():
            self.play_sound('crash')
            raise Exception("Collision Occurred")

        if self.check_wall_collision(self.snake.x[0], self.snake.y[0]):
            self.play_sound('crash')
            raise Exception("Wall Collision!")

    def display_score(self):
        font = pygame.font.SysFont('arial',30)
        score_text = font.render(f"Score: {self.snake.length - 1}", True, (200,200,200))
        self.surface.blit(score_text,(850,10))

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

    def _get_potential_head(self, current_x, current_y, direction):
        next_x, next_y = current_x, current_y
        if direction == 'left':
            next_x -= SIZE
        elif direction == 'right':
            next_x += SIZE
        elif direction == 'up':
            next_y -= SIZE
        elif direction == 'down':
            next_y += SIZE
        return next_x, next_y

    def _get_manhattan_distance(self, p1, p2):
        return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

    def _is_valid_cell_for_astar(self, x, y, snake_coords_set, snake_tail_x, snake_tail_y):
        screen_width, screen_height = self.surface.get_width(), self.surface.get_height()

        if not (0 <= x < screen_width and 0 <= y < screen_height):
            return False

        # A cell is unsafe if it's part of the snake's body, UNLESS it's the very last segment (the tail).
        # The tail's current position is considered free for the next step.
        if (x, y) in snake_coords_set and not ((x == snake_tail_x) and (y == snake_tail_y)):
            return False

        return True

    def find_path_astar(self, start_pos, target_pos, current_snake_coords, initial_snake_direction):
        # Priority queue: (f_score, g_score, x, y, path_directions, current_direction_at_node)
        pq = [(0 + self._get_manhattan_distance(start_pos, target_pos), 0, start_pos[0], start_pos[1], [], initial_snake_direction)]
        
        # Dictionary to store the minimum g_score found to reach a node (x, y, direction)
        # This helps in re-visiting nodes via a cheaper path or different direction
        g_scores = {(start_pos[0], start_pos[1], initial_snake_direction): 0}
        
        # Keep track of paths
        came_from = {} # (x, y, dir_from) -> (prev_x, prev_y, prev_dir)

        snake_coords_set = set(current_snake_coords)
        snake_tail_x, snake_tail_y = current_snake_coords[-1] if current_snake_coords else (-1, -1)

        # Map directions to coordinate changes
        dir_to_delta = {
            'up': (0, -SIZE),
            'down': (0, SIZE),
            'left': (-SIZE, 0),
            'right': (SIZE, 0)
        }

        while pq:
            f_score, g_score, curr_x, curr_y, path, current_dir_at_node = heapq.heappop(pq)
            curr_pos = (curr_x, curr_y)

            # Check if this path is worse than one already found (due to re-adding to heapq)
            if g_score > g_scores.get((curr_x, curr_y, current_dir_at_node), float('inf')):
                continue

            if curr_pos == target_pos:
                # Reconstruct path from came_from
                final_path = []
                current_node = (curr_x, curr_y, current_dir_at_node)
                while current_node != (start_pos[0], start_pos[1], initial_snake_direction):
                    prev_node = came_from.get(current_node)
                    if prev_node is None: # Should not happen if path exists
                        break
                    final_path.insert(0, current_node[2]) # The direction *taken to reach* current_node
                    current_node = prev_node
                # The first direction is the one from the start_pos
                if path: # if path is not empty means we already stored the first move
                     return path
                # if path is empty, reconstruct the actual first move that led to this
                # The `path` variable from the popped item already contains the path directions.
                return path


            for next_dir in dir_to_delta.keys():
                # Prevent immediate U-turn (cannot go from 'up' to 'down' in one step)
                if (current_dir_at_node == 'up' and next_dir == 'down') or \
                   (current_dir_at_node == 'down' and next_dir == 'up') or \
                   (current_dir_at_node == 'left' and next_dir == 'right') or \
                   (current_dir_at_node == 'right' and next_dir == 'left'):
                    continue

                next_x, next_y = self._get_potential_head(curr_x, curr_y, next_dir)
                next_pos = (next_x, next_y)

                if not self._is_valid_cell_for_astar(next_x, next_y, snake_coords_set, snake_tail_x, snake_tail_y):
                    continue

                # Calculate new g_score
                new_g_score = g_score + 1 # Cost of moving one step
                if next_dir != current_dir_at_node: # Add turn penalty if direction changes
                    new_g_score += TURN_PENALTY

                # If this path to next_pos with next_dir is better
                if new_g_score < g_scores.get((next_x, next_y, next_dir), float('inf')):
                    g_scores[(next_x, next_y, next_dir)] = new_g_score
                    h_score = self._get_manhattan_distance(next_pos, target_pos)
                    new_f_score = new_g_score + h_score
                    
                    heapq.heappush(pq, (new_f_score, new_g_score, next_x, next_y, path + [next_dir], next_dir))
                    # Store predecessor for path reconstruction
                    # came_from[(next_x, next_y, next_dir)] = (curr_x, curr_y, current_dir_at_node) # Not needed if path is built iteratively

        return None # No path found


    def agent_astar(self):
        head_x, head_y = self.snake.x[0], self.snake.y[0]
        apple_x, apple_y = self.apple.x, self.apple.y

        current_snake_coords = [(self.snake.x[i], self.snake.y[i]) for i in range(self.snake.length)]
        
        # Strategy 1: Find A* path to apple
        path_to_apple = self.find_path_astar((head_x, head_y), (apple_x, apple_y), current_snake_coords, self.snake.direction)

        if path_to_apple:
            # Simulate to check if this path leads to immediate trap after eating
            simulated_snake_coords = list(current_snake_coords)
            simulated_direction = self.snake.direction

            # Simulate moves up to (but not including) the last step to the apple
            for move_dir in path_to_apple[:-1]:
                simulated_head_x, simulated_head_y = simulated_snake_coords[0]
                new_head_x, new_head_y = self._get_potential_head(simulated_head_x, simulated_head_y, move_dir)
                simulated_snake_coords.insert(0, (new_head_x, new_head_y))
                simulated_snake_coords.pop() # Normal move, tail pops
                simulated_direction = move_dir

            # Now, simulate the final move to the apple (snake grows)
            final_move_dir = path_to_apple[-1]
            simulated_head_x, simulated_head_y = simulated_snake_coords[0]
            new_head_x, new_head_y = self._get_potential_head(simulated_head_x, simulated_head_y, final_move_dir)
            simulated_snake_coords.insert(0, (new_head_x, new_head_y))
            # Tail does NOT pop because the snake grows

            simulated_direction = final_move_dir

            # After simulation, check if there's a path from the new simulated head to its new tail (or any open space)
            # This is a proxy for "not trapping itself". If it can't find a path to its tail after growing, it's dangerous.
            
            simulated_tail_pos = simulated_snake_coords[-1]
            
            path_after_apple = self.find_path_astar(
                simulated_snake_coords[0],
                simulated_tail_pos,
                simulated_snake_coords[:-1], # When finding path to tail, tail is not an obstacle
                simulated_direction
            )

            # If a path to the apple exists AND it doesn't immediately trap us (i.e., we can reach our tail after eating)
            # OR if the snake is very short (length < 5, where trapping is less likely)
            if path_after_apple or self.snake.length < 5:
                first_move_direction = path_to_apple[0]
                if first_move_direction == 'left': self.snake.move_left()
                elif first_move_direction == 'right': self.snake.move_right()
                elif first_move_direction == 'up': self.snake.move_up()
                elif first_move_direction == 'down': self.snake.move_down()
                return # Agent has chosen a move

        # Strategy 2: If no "safe" path to apple, follow the tail (survival strategy)
        tail_x, tail_y = current_snake_coords[-1]
        
        path_to_tail = self.find_path_astar(
            (head_x, head_y),
            (tail_x, tail_y),
            current_snake_coords[:-1], # The tail itself is the target, so it's not an obstacle.
            self.snake.direction
        )
        
        if path_to_tail:
            first_move_direction = path_to_tail[0]
            if first_move_direction == 'left': self.snake.move_left()
            elif first_move_direction == 'right': self.snake.move_right()
            elif first_move_direction == 'up': self.snake.move_up()
            elif first_move_direction == 'down': self.snake.move_down()
            return # Agent has chosen a move

        # Strategy 3: Absolute last resort - if nothing else works, try any safe immediate move
        # This can still lead to a crash if completely trapped
        safe_moves = []
        possible_dirs = ['up', 'down', 'left', 'right']
        # Prioritize based on the current snake direction
        ordered_dirs = [self.snake.direction]
        for d in possible_dirs:
            if d not in ordered_dirs:
                if not ((self.snake.direction == 'up' and d == 'down') or \
                        (self.snake.direction == 'down' and d == 'up') or \
                        (self.snake.direction == 'left' and d == 'right') or \
                        (self.snake.direction == 'right' and d == 'left')):
                    ordered_dirs.append(d)

        for s_dir in ordered_dirs:
            next_x, next_y = self._get_potential_head(head_x, head_y, s_dir)
            # For this last resort, check against entire current body, as we're just trying to not crash *this* step
            if self._is_valid_cell_for_astar(next_x, next_y, set(current_snake_coords), -1, -1): # No special tail handling needed here
                safe_moves.append(s_dir)
        
        if safe_moves:
            first_move_direction = safe_moves[0]
            if first_move_direction == 'left': self.snake.move_left()
            elif first_move_direction == 'right': self.snake.move_right()
            elif first_move_direction == 'up': self.snake.move_up()
            elif first_move_direction == 'down': self.snake.move_down()
        else:
            # No safe moves at all - imminent crash. The game loop will catch this.
            pass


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
                self.agent_astar() # Use the A* agent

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