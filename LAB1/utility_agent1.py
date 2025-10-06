import pygame
from pygame.locals import *
import time
import random
from datetime import datetime
import math
import collections # Specifically for deque in BFS

# --- Game Configuration Constants ---
SIZE = 40
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
BACKGROUND_COLOR = (110, 110, 5)

# Directions for BFS (dx, dy)
# Pixel changes for each direction
DIRECTIONS_PIXEL_CHANGE = {
    'left': (-SIZE, 0),
    'right': (SIZE, 0),
    'up': (0, -SIZE),
    'down': (0, SIZE)
}

# Mapping from (dx, dy) pixel change to direction name
DIRECTION_NAMES = {
    (-SIZE, 0): 'left',
    (SIZE, 0): 'right',
    (0, -SIZE): 'up',
    (0, SIZE): 'down'
}

# Opposite directions for U-turn check
OPPOSITE_DIRECTIONS = {
    'left': 'right',
    'right': 'left',
    'up': 'down',
    'down': 'up'
}


class Apple:
    """
    Represents the food that the snake eats.
    """
    def __init__(self, parent_screen):
        """
        Initializes the Apple object.
        Args:
            parent_screen (pygame.Surface): The Pygame surface (game window) to draw the apple on.
        """
        self.parent_screen = parent_screen
        try:
            self.image = pygame.image.load("resources/apple.png").convert_alpha()
        except pygame.error:
            print("Warning: 'resources/apple.png' not found. Using a red square as placeholder.")
            self.image = pygame.Surface((SIZE, SIZE))
            self.image.fill((255, 0, 0))

        # Initial position, overridden by move
        self.x = 120
        self.y = 120

        # Pre-defined list of apple positions
        self.x_list =[320, 160, 680, 280, 400, 240, 960, 80, 40, 760, 720, 880, 400, 680, 480, 480, 520, 160, 760, 480, 720, 360, 960, 160, 80, 400, 760, 680, 760, 800]
        self.y_list =[560, 40, 440, 280, 240, 560, 80, 200, 240, 80, 80, 520, 720, 360, 680, 760, 680, 320, 80, 360, 720, 120, 280, 280, 320, 680, 320, 40, 520, 600]
        self.count = 0

    def draw(self):
        """Draws the apple on the parent screen at its current (x, y) coordinates."""
        self.parent_screen.blit(self.image, (self.x, self.y))
        pygame.display.flip()

    def move(self):
        """
        Moves the apple to the next position defined in x_list and y_list.
        It uses the 'count' to cycle through the pre-defined positions.
        """
        self.x = self.x_list[self.count]
        self.y = self.y_list[self.count]
        self.count = (self.count + 1) % len(self.x_list)


class Snake:
    """
    Represents the snake controlled by the player (or agent).
    """
    def __init__(self, parent_screen):
        """
        Initializes the Snake object.
        Args:
            parent_screen (pygame.Surface): The Pygame surface to draw the snake on.
        """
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
        """Sets the snake's direction to 'left', preventing immediate U-turns."""
        if self.direction != 'right':
            self.direction = 'left'

    def move_right(self):
        """Sets the snake's direction to 'right', preventing immediate U-turns."""
        if self.direction != 'left':
            self.direction = 'right'

    def move_up(self):
        """Sets the snake's direction to 'up', preventing immediate U-turns."""
        if self.direction != 'down':
            self.direction = 'up'

    def move_down(self):
        """Sets the snake's direction to 'down', preventing immediate U-turns."""
        if self.direction != 'up':
            self.direction = 'down'

    def walk(self):
        """
        Updates the snake's position based on its current direction.
        Each body segment follows the segment in front of it, and the head moves
        according to the current direction.
        """
        # Shift body segments
        for i in range(self.length - 1, 0, -1):
            self.x[i] = self.x[i-1]
            self.y[i] = self.y[i-1]

        # Move head based on current direction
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
        """Draws all segments of the snake on the parent screen."""
        for i in range(self.length):
            self.parent_screen.blit(self.image, (self.x[i], self.y[i]))

    def increase_length(self):
        """
        Increases the snake's length by adding a new segment.
        The actual position of the new segment will be set in the next walk cycle.
        """
        self.length += 1
        self.x.append(-1) # Placeholder, will be updated by walk()
        self.y.append(-1) # Placeholder, will be updated by walk()


class Game:
    """
    Manages the overall game logic, including initialization,
    game loop, score, time, and collision detection.
    """
    def __init__(self):
        """Initializes the Pygame environment and game components."""
        pygame.init()
        pygame.display.set_caption("Codebasics Snake And Apple Game")

        pygame.mixer.init()
        self.play_background_music()

        self.surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.surface.fill(BACKGROUND_COLOR)

        self.snake = Snake(self.surface)
        self.snake.draw()
        self.apple = Apple(self.surface)
        self.apple.draw()

        self.elapsed_time = ""

        # Adjust game speed for AI agents. Smaller value means faster.
        self.game_speed = 0.05 # Initial speed

        self.start_time = time.time()

        # Agent control mode: 'manual', 'greedy', 'utility', 'intelligent'
        # Change this to switch between modes.
        self.agent_mode = 'intelligent' # Set to intelligent for testing this fix
        print(f"Agent mode set to: {self.agent_mode}")
        print("Press 'Enter' to restart. Press 'Escape' to quit.")


    def play_background_music(self):
        """Loads and plays background music in an infinite loop."""
        try:
            pygame.mixer.music.load('resources/bg_music_1.mp3')
            pygame.mixer.music.play(-1, 0)
        except pygame.error:
            print("Warning: 'resources/bg_music_1.mp3' not found. Background music will not play.")

    def play_sound(self, sound_name):
        """
        Plays a specific sound effect based on its name.
        Args:
            sound_name (str): The name of the sound ('crash' or 'ding').
        """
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
        """Resets the game state for a new round after game over."""
        self.snake = Snake(self.surface)
        self.apple = Apple(self.surface)
        self.elapsed_time = ""
        self.snake.best_time = ""
        self.start_time = time.time()
        self.game_speed = 0.05 # Reset speed for new game

    def is_collision(self, x1, y1, x2, y2):
        """
        Checks for collision between two square objects.
        Args:
            x1, y1 (int): Coordinates (top-left) of the first object.
            x2, y2 (int): Coordinates (top-left) of the second object.
        Returns:
            bool: True if collision occurs, False otherwise.
        """
        # Check if the rectangles overlap
        if x1 < x2 + SIZE and x1 + SIZE > x2 and \
           y1 < y2 + SIZE and y1 + SIZE > y2:
            return True
        return False

    def self_collision(self):
        """
        Checks if the snake's head has collided with any of its own body segments.
        Returns:
            bool: True if self-collision occurs, False otherwise.
        """
        for i in range(3, self.snake.length): # Check from 3rd segment to avoid immediate neck
            if self.is_collision(self.snake.x[0], self.snake.y[0], self.snake.x[i], self.snake.y[i]):
                return True
        return False

    def check_wall_collision(self):
        """
        Checks if the snake's head has collided with any of the screen boundaries (walls).
        Returns:
            bool: True if a wall collision occurs, False otherwise.
        """
        head_x, head_y = self.snake.x[0], self.snake.y[0]
        
        if head_x < 0 or head_x >= SCREEN_WIDTH:
            return True
        if head_y < 0 or head_y >= SCREEN_HEIGHT:
            return True
        return False

    def render_background(self):
        """Loads and blits the background image onto the game surface."""
        try:
            bg = pygame.image.load("resources/background.jpg").convert()
            self.surface.blit(bg, (0,0))
        except pygame.error:
            print("Warning: 'resources/background.jpg' not found. Using solid background color.")
            self.surface.fill(BACKGROUND_COLOR)

    def play(self):
        """
        Performs one full step of the game:
        1. Renders the background, snake, and apple.
        2. Updates and displays score and time.
        3. Checks for eating apple, self-collision, and wall collision.
        """
        self.render_background()
        self.snake.walk()
        self.apple.draw()
        self.display_score()
        self.display_time(False)
        pygame.display.flip()

        # Check for eating apple
        if self.is_collision(self.snake.x[0], self.snake.y[0], self.apple.x, self.apple.y):
            self.display_time(True) # Record time taken for this apple
            self.play_sound("ding")
            self.snake.increase_length()
            # Increase speed gradually as snake grows
            # Speed cap at 0.02 to prevent it from becoming too fast for display
            if (self.snake.length - 1) % 5 == 0 and self.game_speed > 0.02:
                self.game_speed -= 0.005
            self.apple.move()

        # Check for game over conditions
        if self.self_collision():
            self.play_sound('crash')
            raise Exception("Collision Occurred: Snake hit itself!")

        if self.check_wall_collision():
            self.play_sound('crash')
            raise Exception("Collision Occurred: Snake hit a wall!")

    def display_score(self):
        """Renders and displays the current score on the screen."""
        font = pygame.font.SysFont('arial',30)
        score_text = font.render(f"Score: {self.snake.length - 1}", True, (200,200,200))
        self.surface.blit(score_text,(SCREEN_WIDTH - score_text.get_width() - 10, 10)) # Top right

    def display_time(self, score_t=False):
        """
        Renders and displays the elapsed time on the screen.
        Args:
            score_t (bool): If True, captures the current elapsed time as the 'best_time'
                            (time to eat an apple).
        """
        font = pygame.font.SysFont('arial', 30)
        elapsed_seconds = int(time.time() - self.start_time)
        minutes = elapsed_seconds // 60
        seconds = elapsed_seconds % 60
        time_string = f"{minutes:02d}:{seconds:02d}"
        self.elapsed_time = time_string

        if score_t:
            self.snake.best_time = time_string

        time_text = font.render(f"Time: {time_string}", True, (200, 200, 200))
        self.surface.blit(time_text, (10, 10)) # Top left

    def show_game_over(self, message="Game Over!"):
        """
        Displays the game over screen with the final score, best apple eating time,
        total game time, and instructions to restart/exit.
        """
        self.render_background()
        font = pygame.font.SysFont('arial', 30)
        big_font = pygame.font.SysFont('arial', 50, bold=True)

        game_over_text = big_font.render("GAME OVER!", True, (255, 0, 0))
        self.surface.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 100))

        line1 = font.render(f"Reason: {message}", True, (255, 255, 255))
        self.surface.blit(line1, (SCREEN_WIDTH // 2 - line1.get_width() // 2, 200))

        line2 = font.render(f"Your Score: {self.snake.length - 1}", True, (255, 255, 255))
        self.surface.blit(line2, (SCREEN_WIDTH // 2 - line2.get_width() // 2, 350))

        line3 = font.render(f"Last Apple Time: {self.snake.best_time}", True, (255, 255, 255))
        self.surface.blit(line3, (SCREEN_WIDTH // 2 - line3.get_width() // 2, 400))

        line4 = font.render(f"Total Game Time: {self.elapsed_time}", True, (255, 255, 255))
        self.surface.blit(line4, (SCREEN_WIDTH // 2 - line4.get_width() // 2, 450))

        line5 = font.render("Press Enter to Play Again or Escape to Exit", True, (255, 255, 255))
        self.surface.blit(line5, (SCREEN_WIDTH // 2 - line5.get_width() // 2, 550))

        pygame.mixer.music.pause()
        pygame.display.flip()

    def _get_potential_head(self, current_x, current_y, direction):
        """
        Calculates the potential next head position based on a given direction.
        Args:
            current_x, current_y (int): Current pixel coordinates of the head.
            direction (str): The direction ('left', 'right', 'up', 'down').
        Returns:
            tuple: (next_head_x, next_head_y) pixel coordinates.
        """
        dx_px, dy_px = DIRECTIONS_PIXEL_CHANGE.get(direction, (0, 0))
        return current_x + dx_px, current_y + dy_px

    def _is_valid_grid_position(self, grid_x, grid_y):
        """Checks if a grid position is within screen boundaries."""
        grid_width, grid_height = self._get_grid_dimensions()
        return 0 <= grid_x < grid_width and 0 <= grid_y < grid_height

    def _is_grid_colliding_with_obstacles(self, grid_x, grid_y, obstacles):
        """Checks if a grid position is in the set of obstacles."""
        return (grid_x, grid_y) in obstacles

    def _calculate_distance(self, x1, y1, x2, y2):
        """
        Calculates the Euclidean distance between two points.
        Args:
            x1, y1 (int): Coordinates of the first point.
            x2, y2 (int): Coordinates of the second point.
        Returns:
            float: The Euclidean distance.
        """
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

    def _take_safe_move(self):
        """
        Fallback strategy: try to make a move that doesn't immediately result in collision.
        Prioritize staying straight, then turning. This is a crucial safety net.
        """
        current_head_x, current_head_y = self.snake.x[0], self.snake.y[0]

        # Obstacles for this fallback are the snake's CURRENT body segments.
        # The tail *will* move if the snake is not eating, so it's not an obstacle.
        # If the snake is length 1, there are no body obstacles.
        current_body_obstacles_grid = set()
        for i in range(self.snake.length - 1): # Exclude the very last segment (current tail)
            current_body_obstacles_grid.add(self._get_grid_coordinates(self.snake.x[i], self.snake.y[i]))


        preferred_directions = {
            'up': ['up', 'left', 'right'],
            'down': ['down', 'right', 'left'],
            'left': ['left', 'down', 'up'],
            'right': ['right', 'up', 'down'],
        }
        directions_to_try = preferred_directions.get(self.snake.direction, ['up', 'down', 'left', 'right'])

        for d in directions_to_try:
            potential_head_pixel_x, potential_head_pixel_y = self._get_potential_head(current_head_x, current_head_y, d)
            potential_head_grid = self._get_grid_coordinates(potential_head_pixel_x, potential_head_pixel_y)
            
            # Check for wall collision
            if not self._is_valid_grid_position(*potential_head_grid):
                continue

            # Check for self-collision with the current body (excluding current tail)
            if self._is_grid_colliding_with_obstacles(*potential_head_grid, current_body_obstacles_grid):
                continue
            
            # If we reach here, this is a safe move. Apply it and return.
            if d == 'left':
                self.snake.move_left()
            elif d == 'right':
                self.snake.move_right()
            elif d == 'up':
                self.snake.move_up()
            elif d == 'down':
                self.snake.move_down()
            return

        # If no safe move found (e.g., completely trapped)
        print("Agent is trapped! No immediate safe move found. Game will end.")


    # --- Greedy Agent (Original "Utility Agent") ---
    def greedy_agent(self):
        """
        A basic greedy agent (one-step lookahead) that tries to minimize distance to apple.
        This agent does not use BFS for pathfinding and may get stuck or crash easily.
        """
        current_head_x, current_head_y = self.snake.x[0], self.snake.y[0]
        apple_x, apple_y = self.apple.x, self.apple.y

        best_utility = -float('inf')
        best_direction = None

        for d_name in DIRECTIONS_PIXEL_CHANGE.keys():
            # Prevent immediate U-turns
            if d_name == OPPOSITE_DIRECTIONS.get(self.snake.direction, ''):
                continue

            potential_head_x, potential_head_y = self._get_potential_head(current_head_x, current_head_y, d_name)
            
            current_utility = self._calculate_move_utility(
                potential_head_x, potential_head_y, apple_x, apple_y
            )

            if current_utility > best_utility:
                best_utility = current_utility
                best_direction = d_name
        
        if best_direction and best_utility > -float('inf'):
            if best_direction == 'left':
                self.snake.move_left()
            elif best_direction == 'right':
                self.snake.move_right()
            elif best_direction == 'up':
                self.snake.move_up()
            elif best_direction == 'down':
                self.snake.move_down()
        else:
            # Fallback if no "best" (non-colliding) move found by utility
            self._take_safe_move()

    # --- Utility Agent (BFS-based to always move towards apple) ---
    def utility_agent(self):
        """
        A utility agent that uses BFS to find a path to the apple.
        It will always move along the shortest path to the apple if one exists,
        avoiding immediate collisions with walls or its own body (excluding the tail).
        If no path to the apple is found, it falls back to a safe move.
        """
        head_pixel_x, head_pixel_y = self.snake.x[0], self.snake.y[0]
        apple_pixel_x, apple_pixel_y = self.apple.x, self.apple.y

        head_grid = self._get_grid_coordinates(head_pixel_x, head_pixel_y)
        apple_grid = self._get_grid_coordinates(apple_pixel_x, apple_pixel_y)

        # Obstacles for BFS for this agent: The snake's current body segments,
        # EXCLUDING the tail's current position, because the tail will move forward
        # if the snake doesn't eat the apple.
        obstacles_for_apple_path = set()
        for i in range(self.snake.length - 1): # All segments from head to second-to-last
            obstacles_for_apple_path.add(self._get_grid_coordinates(self.snake.x[i], self.snake.y[i]))

        # Find the shortest path to the apple using BFS
        path_to_apple = self._bfs(head_grid, apple_grid, obstacles_for_apple_path)

        if path_to_apple:
            # Take the first step on the path
            next_step_grid = path_to_apple[0]
            chosen_direction = DIRECTION_NAMES.get(
                (next_step_grid[0] * SIZE - head_pixel_x, next_step_grid[1] * SIZE - head_pixel_y)
            )
            
            if chosen_direction: # Should always be true if path_to_apple exists and it's a valid neighbor
                if chosen_direction == 'left': self.snake.move_left()
                elif chosen_direction == 'right': self.snake.move_right()
                elif chosen_direction == 'up': self.snake.move_up()
                elif chosen_direction == 'down': self.snake.move_down()
                return # Move applied
        
        # If no path to apple found (e.g., trapped, or apple is unreachable),
        # fall back to a generic safe move.
        self._take_safe_move()

    # --- Intelligent Agent (BFS) ---

    def _get_grid_coordinates(self, pixel_x, pixel_y):
        """Converts pixel coordinates to grid coordinates."""
        return pixel_x // SIZE, pixel_y // SIZE

    def _get_pixel_coordinates(self, grid_x, grid_y):
        """Converts grid coordinates to pixel coordinates."""
        return grid_x * SIZE, grid_y * SIZE
    
    def _get_grid_dimensions(self):
        """Returns the grid dimensions (width_in_cells, height_in_cells)."""
        return SCREEN_WIDTH // SIZE, SCREEN_HEIGHT // SIZE

    def _get_simulated_snake_body(self, proposed_head_grid, is_eating_apple):
        """
        Calculates the grid coordinates of the snake's body segments *after* one prospective move.
        This set of coordinates represents the obstacles for BFS pathfinding from the new head position.
        
        Args:
            proposed_head_grid (tuple): (grid_x, grid_y) of where the head will move.
            is_eating_apple (bool): True if the proposed move leads to eating the apple.
        Returns:
            set: A set of (grid_x, grid_y) tuples representing the simulated snake's body (obstacles).
        """
        simulated_body_obstacles = set()
        
        # The new head position is always an obstacle (part of the snake's body)
        simulated_body_obstacles.add(proposed_head_grid) 

        # All current body segments (except the very last one, which is the tail)
        # will shift forward. These are part of the new body.
        # This loop correctly includes all segments from current x[0] to x[length-2].
        for i in range(self.snake.length - 1): 
            simulated_body_obstacles.add(self._get_grid_coordinates(self.snake.x[i], self.snake.y[i]))

        # Crucial: If eating, the current tail position does NOT become free; it's also occupied.
        # If not eating, the current tail position DOES become free.
        if is_eating_apple and self.snake.length > 0:
            current_tail_grid = self._get_grid_coordinates(self.snake.x[self.snake.length - 1], self.snake.y[self.snake.length - 1])
            simulated_body_obstacles.add(current_tail_grid)
            
        return simulated_body_obstacles


    def _bfs(self, start_node, target_node, obstacles, find_longest_path=False):
        """
        Performs a Breadth-First Search to find a path.
        Args:
            start_node (tuple): (grid_x, grid_y) of the starting point.
            target_node (tuple): (grid_x, grid_y) of the target point. Can be None if find_longest_path is True.
            obstacles (set): A set of (grid_x, grid_y) tuples representing blocked cells.
            find_longest_path (bool): If True, BFS will find the longest path to any reachable empty cell,
                                      useful for snake survival when apple is unreachable.
        Returns:
            list or None: A list of (grid_x, grid_y) nodes representing the path from
                          start_node to target_node (excluding start_node),
                          or None if no path is found. If find_longest_path is True,
                          returns path to the farthest reachable non-obstacle cell.
        """
        q = collections.deque()
        q.append(start_node)
        
        parent_map = {start_node: None}
        visited = {start_node}
        
        grid_width, grid_height = self._get_grid_dimensions()

        farthest_node = start_node
        max_dist = 0

        while q:
            current_node = q.popleft()

            # Target found for shortest path (not longest path mode)
            if not find_longest_path and current_node == target_node:
                path = []
                temp_node = current_node
                while parent_map[temp_node] is not None:
                    path.append(temp_node)
                    temp_node = parent_map[temp_node]
                path.reverse()
                return path

            # Explore neighbors
            for dx_px, dy_px in DIRECTIONS_PIXEL_CHANGE.values():
                neighbor_pixel_x = self._get_pixel_coordinates(*current_node)[0] + dx_px
                neighbor_pixel_y = self._get_pixel_coordinates(*current_node)[1] + dy_px
                
                neighbor_grid_x, neighbor_grid_y = self._get_grid_coordinates(neighbor_pixel_x, neighbor_pixel_y)
                next_node = (neighbor_grid_x, neighbor_grid_y)

                # Check boundaries and obstacles
                # A node is valid if it's within bounds, not already visited, AND not an obstacle.
                # Exception: The start_node itself, if it's considered an obstacle, should still be processed initially.
                # Our current structure handles this by adding start_node to visited initially.
                if self._is_valid_grid_position(*next_node) and \
                   next_node not in visited and \
                   not self._is_grid_colliding_with_obstacles(*next_node, obstacles): # Check against obstacles
                    
                    visited.add(next_node)
                    parent_map[next_node] = current_node
                    q.append(next_node)

                    # Update farthest node if in find_longest_path mode
                    if find_longest_path:
                        # Path length is from start_node to next_node
                        path_len = 0
                        temp_node = next_node
                        while parent_map[temp_node] is not None: # Traverse back to start
                            path_len += 1
                            temp_node = parent_map[temp_node]
                        if path_len > max_dist:
                            max_dist = path_len
                            farthest_node = next_node
        
        # If target_node was not found (or if find_longest_path is True)
        if find_longest_path:
            # Reconstruct path to farthest_node if one was found (and it's not the start node itself)
            if farthest_node != start_node:
                path = []
                current_node = farthest_node
                while current_node != start_node:
                    path.append(current_node)
                    current_node = parent_map[current_node]
                path.reverse()
                return path
            
        return None # No path found or no longer path found than just staying still


    def intelligent_agent(self):
        """
        An intelligent agent that uses BFS to find the shortest path to the apple.
        It prioritizes safety by ensuring a path to the tail exists after each potential move.
        If no safe path to the apple, it seeks the longest safe path to survive.
        """
        head_pixel_x, head_pixel_y = self.snake.x[0], self.snake.y[0]
        apple_pixel_x, apple_pixel_y = self.apple.x, self.apple.y

        head_grid = self._get_grid_coordinates(head_pixel_x, head_pixel_y)
        apple_grid = self._get_grid_coordinates(apple_pixel_x, apple_pixel_y)
        current_tail_grid = self._get_grid_coordinates(self.snake.x[-1], self.snake.y[-1])

        # List to store viable moves (direction_name, path_to_apple_length_if_found)
        # Storing length allows picking the shortest path to apple later if multiple are safe.
        safe_apple_moves = [] 
        
        # 1. Evaluate each possible next move
        for d_name in DIRECTIONS_PIXEL_CHANGE.keys():
            if d_name == OPPOSITE_DIRECTIONS.get(self.snake.direction, ''):
                continue # Prevent U-turns

            proposed_head_pixel_x, proposed_head_pixel_y = self._get_potential_head(head_pixel_x, head_pixel_y, d_name)
            proposed_head_grid = self._get_grid_coordinates(proposed_head_pixel_x, proposed_head_pixel_y)

            # Check for immediate collision with wall
            if not self._is_valid_grid_position(*proposed_head_grid):
                continue
            
            is_eating_apple = (proposed_head_grid == apple_grid)

            # --- Simulate the snake's body AFTER this proposed move ---
            # This 'simulated_obstacles' set will be used for ALL subsequent BFS checks
            # (path to apple AND path to tail) to accurately reflect the future game state.
            simulated_obstacles = self._get_simulated_snake_body(proposed_head_grid, is_eating_apple)

            # Important: The proposed_head_grid itself is part of the simulated_obstacles.
            # We must ensure it's not trying to move into a *statically* occupied spot in the simulated body,
            # unless that spot is the apple (which it will eat).
            # If proposed_head_grid is in simulated_obstacles, and it's NOT the apple, then it's an immediate self-collision.
            if proposed_head_grid in simulated_obstacles and not is_eating_apple:
                continue

            # --- Check if path to apple exists from this simulated state ---
            path_to_apple_from_next_head = self._bfs(proposed_head_grid, apple_grid, simulated_obstacles)
            
            # --- Determine the target for the "path to tail" check ---
            target_tail_grid_for_check = None
            if is_eating_apple:
                # If eating, the tail stays in place. The target is the current tail position.
                target_tail_grid_for_check = current_tail_grid
            elif self.snake.length > 1:
                # If not eating, the tail moves. The new tail will be where the 2nd to last segment currently is.
                target_tail_grid_for_check = self._get_grid_coordinates(self.snake.x[self.snake.length - 2], self.snake.y[self.snake.length - 2])
            else: # Snake length is 1, tail is head. The target is the new head.
                target_tail_grid_for_check = proposed_head_grid
                
            # --- Perform "path to tail" safety check ---
            is_path_to_tail_safe = False
            if target_tail_grid_for_check is not None:
                # The target_tail_grid_for_check itself *must not* be an obstacle for the BFS to succeed.
                # If the snake has to reach its own (new) tail, that tail cell needs to be free for the path.
                # However, if target_tail_grid_for_check *is* an obstacle (e.g. for length 1, or if eating),
                # we need to be careful.
                
                # Create a temporary obstacle set for the tail-check BFS.
                # This set should include all parts of the *simulated body*,
                # EXCEPT the target tail cell itself (if the tail is the target for BFS to *reach*).
                
                temp_obstacles_for_tail_bfs = simulated_obstacles.copy()
                # If the target tail cell is *part of the simulated body* but is the goal, remove it temporarily.
                # This applies when eating (tail remains occupied) or for length 1 snake (tail is head).
                if target_tail_grid_for_check in temp_obstacles_for_tail_bfs:
                    temp_obstacles_for_tail_bfs.remove(target_tail_grid_for_check)

                path_to_tail_after_move = self._bfs(proposed_head_grid, target_tail_grid_for_check, temp_obstacles_for_tail_bfs)
                is_path_to_tail_safe = (path_to_tail_after_move is not None)
            else: # Should not happen if target_tail_grid_for_check is properly set
                is_path_to_tail_safe = False # Default to unsafe if no clear tail target

            # If a path to apple exists AND a path to tail exists (ensuring no self-trap)
            if path_to_apple_from_next_head is not None and is_path_to_tail_safe:
                safe_apple_moves.append((d_name, len(path_to_apple_from_next_head))) # Store direction and path length

        # --- Decision Making (Prioritize apple, then survival) ---
        chosen_direction = None

        if safe_apple_moves:
            # Sort by shortest path to apple
            safe_apple_moves.sort(key=lambda x: x[1]) 
            
            # Prefer current direction if it's among the shortest paths to apple
            current_dir_in_safe_apple_moves = next((m[0] for m in safe_apple_moves if m[0] == self.snake.direction), None)
            if current_dir_in_safe_apple_moves:
                chosen_direction = current_dir_in_safe_apple_moves
            else:
                chosen_direction = safe_apple_moves[0][0] # Otherwise, pick the shortest path
        else:
            # No path to apple that guarantees tail access. Now, try to survive by finding longest path.
            best_survival_direction = None
            max_survival_path_length = -1 # Represents path length to farthest reachable empty cell

            # Check each possible direct neighbor move
            for d_name in DIRECTIONS_PIXEL_CHANGE.keys():
                if d_name == OPPOSITE_DIRECTIONS.get(self.snake.direction, ''):
                    continue

                proposed_head_pixel_x, proposed_head_pixel_y = self._get_potential_head(head_pixel_x, head_pixel_y, d_name)
                proposed_head_grid = self._get_grid_coordinates(proposed_head_pixel_x, proposed_head_pixel_y)

                if not self._is_valid_grid_position(*proposed_head_grid):
                    continue
                
                # For survival pathfinding, we always simulate a non-eating move (tail moves)
                simulated_obstacles_for_survival = self._get_simulated_snake_body(proposed_head_grid, is_eating_apple=False)
                
                # Immediate self-collision check for survival moves
                # If the proposed head is within the simulated body, it's a collision
                if proposed_head_grid in simulated_obstacles_for_survival:
                    continue

                # Find the longest path from proposed_head_grid to any *reachable empty cell*
                # The target node is None for longest path mode.
                longest_path_from_move = self._bfs(proposed_head_grid, None, simulated_obstacles_for_survival, find_longest_path=True)
                
                # The length of the longest path gives us an idea of how much free space is accessible.
                current_path_length = len(longest_path_from_move) if longest_path_from_move else 0
                
                # If no "path" found, but the move itself is valid (e.g., length 1 snake to adjacent cell)
                if current_path_length == 0 and proposed_head_grid not in simulated_obstacles_for_survival:
                     current_path_length = 1 # Consider direct move as length 1 path
                
                if current_path_length > max_survival_path_length:
                    max_survival_path_length = current_path_length
                    best_survival_direction = d_name

            if best_survival_direction:
                chosen_direction = best_survival_direction

        # 3. Execute the chosen move or fall back
        if chosen_direction:
            if chosen_direction == 'left': self.snake.move_left()
            elif chosen_direction == 'right': self.snake.move_right()
            elif chosen_direction == 'up': self.snake.move_up()
            elif chosen_direction == 'down': self.snake.move_down()
        else:
            # Ultimate fallback: If no intelligent path (apple or survival) found, take any immediately safe move.
            # This should only happen if the snake is truly boxed in and about to crash.
            print("Intelligent agent couldn't find a path to apple or a long survival path. Falling back to _take_safe_move().")
            self._take_safe_move()


    def run(self):
        """
        The main game loop. Handles events, updates game state, and controls game flow.
        """
        running = True
        pause = False

        while running:
            for event in pygame.event.get():
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        running = False

                    if event.key == K_RETURN:
                        pygame.mixer.music.unpause()
                        if pause: # If paused, hitting return means starting a new game
                            self.reset()
                        pause = False # Unpause (or start new game)

                    # Manual control for player (only if agent_mode is 'manual')
                    if self.agent_mode == 'manual':
                        if event.key == K_LEFT:
                            self.snake.move_left()
                        if event.key == K_RIGHT:
                            self.snake.move_right()
                        if event.key == K_UP:
                            self.snake.move_up()
                        if event.key == K_DOWN:
                            self.snake.move_down()

                elif event.type == QUIT:
                    running = False

            # Agent movement control based on selected mode
            if not pause:
                if self.agent_mode == 'greedy': # Renamed from 'utility'
                    self.greedy_agent()
                elif self.agent_mode == 'utility': # New BFS-based utility agent
                    self.utility_agent()
                elif self.agent_mode == 'intelligent':
                    self.intelligent_agent()
                # If agent_mode is 'manual', player input from KEYDOWN events takes precedence.

            try:
                if not pause:
                    self.play()
            except Exception as e:
                self.show_game_over(str(e))
                pause = True

            time.sleep(self.game_speed)


# Entry point of the game application.
if __name__ == '__main__':
    game = Game()
    game.run()