import pygame
from pygame.locals import *
import time
import random
from datetime import datetime
import math
import collections # Specifically for deque in BFS

# --- Game Configuration Constants ---
SIZE = 40
BACKGROUND_COLOR = (110, 110, 5)

# Directions for BFS (dx, dy)
DIRECTIONS = {
    'left': (-SIZE, 0),
    'right': (SIZE, 0),
    'up': (0, -SIZE),
    'down': (0, SIZE)
}

# Mapping from (dx, dy) to direction name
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

        self.x = 120
        self.y = 120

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
        """Draws all segments of the snake on the parent screen."""
        for i in range(self.length):
            self.parent_screen.blit(self.image, (self.x[i], self.y[i]))

    def increase_length(self):
        """
        Increases the snake's length by adding a new segment.
        The actual position of the new segment will be set in the next walk cycle.
        """
        self.length += 1
        self.x.append(-1)
        self.y.append(-1)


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

        self.surface = pygame.display.set_mode((1000, 800))
        self.surface.fill(BACKGROUND_COLOR)

        self.snake = Snake(self.surface)
        self.snake.draw()
        self.apple = Apple(self.surface)
        self.apple.draw()

        self.elapsed_time = ""

        self.game_speed = 0.1 # Faster for agent performance
        self.start_time = time.time()

        # Agent control mode: 'manual', 'utility', 'intelligent'
        self.agent_mode = 'intelligent' # Set default agent mode here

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
        self.game_speed = 0.1 # Reset speed for new game

    def is_collision(self, x1, y1, x2, y2):
        """
        Checks for collision between two square objects.
        Args:
            x1, y1 (int): Coordinates (top-left) of the first object.
            x2, y2 (int): Coordinates (top-left) of the second object.
        Returns:
            bool: True if collision occurs, False otherwise.
        """
        if x1 >= x2 and x1 < x2 + SIZE:
            if y1 >= y2 and y1 < y2 + SIZE:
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
        screen_width, screen_height = self.surface.get_width(), self.surface.get_height()

        if head_x < 0 or head_x >= screen_width:
            return True
        if head_y < 0 or head_y >= screen_height:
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
        """Renders and displays the current score on the screen."""
        font = pygame.font.SysFont('arial',30)
        score_text = font.render(f"Score: {self.snake.length - 1}", True, (200,200,200))
        self.surface.blit(score_text,(850,10))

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
        self.surface.blit(time_text, (10, 10))

    def show_game_over(self, message="Game Over!"):
        """
        Displays the game over screen with the final score, best apple eating time,
        total game time, and instructions to restart/exit.
        """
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
        """
        Calculates the potential next head position based on a given direction.
        Args:
            current_direction (str): The direction ('left', 'right', 'up', 'down').
        Returns:
            tuple: (next_head_x, next_head_y) coordinates.
        """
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
        """
        Checks if a potential next head position would result in a wall or self-collision.
        Does NOT modify the snake's actual position.
        Args:
            next_head_x (int): The potential x-coordinate of the snake's head.
            next_head_y (int): The potential y-coordinate of the snake's head.
        Returns:
            bool: True if a collision (wall or self) would occur, False otherwise.
        """
        screen_width, screen_height = self.surface.get_width(), self.surface.get_height()

        # Check wall collision
        if not (0 <= next_head_x < screen_width and 0 <= next_head_y < screen_height):
            return True

        # Check self-collision against existing body segments
        # For agent pathfinding, we consider the *entire* current body as an obstacle.
        # When BFS is calculating a path, the tail will move, freeing up its current spot,
        # but for a simple check, the body is a no-go zone.
        for i in range(self.snake.length): # Check all segments including head for next move
            if self.is_collision(next_head_x, next_head_y, self.snake.x[i], self.snake.y[i]):
                # If the proposed move is to the *current* tail position, it's generally safe
                # because the tail will move in the next step. This is a common nuance for Snake BFS.
                # However, for simplicity here, we'll treat it as an obstacle unless specified.
                # For BFS, we pass a specific `obstacles` set.
                return True
        return False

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
        # Define the order of preferred directions relative to current direction
        preferred_directions = {
            'up': ['up', 'left', 'right'],
            'down': ['down', 'right', 'left'],
            'left': ['left', 'down', 'up'],
            'right': ['right', 'up', 'down'],
        }

        # Get list of directions to try, starting with current direction
        directions_to_try = preferred_directions.get(self.snake.direction, ['up', 'down', 'left', 'right'])

        # Get the actual coordinates of the snake's body segments, excluding the tail,
        # as the tail's position will be free in the next step.
        snake_body_for_safe_move = set(
            (self.snake.x[i], self.snake.y[i]) for i in range(self.snake.length - 1)
        ) # Exclude the very last segment (tail)


        for d in directions_to_try:
            potential_head_x, potential_head_y = self._get_potential_head(d)
            
            # Check wall collision
            is_wall_colliding = not (0 <= potential_head_x < self.surface.get_width() and \
                                     0 <= potential_head_y < self.surface.get_height())

            is_self_colliding_now = False
            # Check collision with body segments, assuming snake's current position (not future)
            # Collision if the potential head lands on any *current* body segment, excluding the current tail.
            if (potential_head_x, potential_head_y) in snake_body_for_safe_move:
                is_self_colliding_now = True
            
            # Prevent immediate U-turn (already handled by snake.move_X but good to double check)
            is_u_turn = (d == OPPOSITE_DIRECTIONS.get(self.snake.direction, ''))


            if not is_wall_colliding and not is_self_colliding_now and not is_u_turn:
                if d == 'left':
                    self.snake.move_left()
                elif d == 'right':
                    self.snake.move_right()
                elif d == 'up':
                    self.snake.move_up()
                elif d == 'down':
                    self.snake.move_down()
                return # Found a safe move and applied it

        # If no safe move found (e.g., completely trapped) - game will end next turn
        print("Agent is trapped! No safe move found, game will end.")


    # --- Utility-Based Agent (from previous request - less effective for high scores) ---
    def _calculate_move_utility(self, next_head_x, next_head_y, apple_x, apple_y):
        """
        Calculates the utility of a potential move.
        Higher utility means a better move.
        Returns -float('inf') if the move is a collision.
        """
        if self._is_potential_move_colliding(next_head_x, next_head_y):
            return -float('inf')

        distance_to_apple = self._calculate_distance(next_head_x, next_head_y, apple_x, apple_y)
        utility = -distance_to_apple # Closer to apple -> higher utility (less negative)
        return utility

    def basic_utility_agent(self):
        """
        A basic utility-based agent (greedy, one step lookahead).
        This version will likely get stuck often, as it lacks pathfinding.
        """
        current_head_x, current_head_y = self.snake.x[0], self.snake.y[0]
        apple_x, apple_y = self.apple.x, self.apple.y

        possible_moves = {
            'up': self.snake.move_up,
            'down': self.snake.move_down,
            'left': self.snake.move_left,
            'right': self.snake.move_right
        }

        best_utility = -float('inf')
        best_direction = None

        for d_name in possible_moves.keys():
            potential_head_x, potential_head_y = self._get_potential_head(d_name)
            
            # Explicitly prevent U-turns in agent's consideration
            if d_name == OPPOSITE_DIRECTIONS.get(self.snake.direction, ''):
                continue # Skip U-turn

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
            # Fallback if no "best" move found (e.g., all direct paths lead to collision)
            self._take_safe_move()

    # --- New: BFS for "Intelligent Agent" ---

    def _get_grid_coordinates(self, pixel_x, pixel_y):
        """Converts pixel coordinates to grid coordinates."""
        return pixel_x // SIZE, pixel_y // SIZE

    def _get_pixel_coordinates(self, grid_x, grid_y):
        """Converts grid coordinates to pixel coordinates."""
        return grid_x * SIZE, grid_y * SIZE

    def _get_snake_body_grid_coords(self, include_head=True):
        """
        Returns the current snake body segments in grid coordinates.
        If include_head is False, the head's position is excluded.
        """
        body_coords = set()
        start_index = 0 if include_head else 1
        for i in range(start_index, self.snake.length):
            body_coords.add(self._get_grid_coordinates(self.snake.x[i], self.snake.y[i]))
        return body_coords
    
    def _get_grid_dimensions(self):
        """Returns the grid dimensions (width_in_cells, height_in_cells)."""
        return self.surface.get_width() // SIZE, self.surface.get_height() // SIZE


    def _bfs(self, start_node, target_node, obstacles):
        """
        Performs a Breadth-First Search to find the shortest path.
        Args:
            start_node (tuple): (grid_x, grid_y) of the starting point.
            target_node (tuple): (grid_x, grid_y) of the target point.
            obstacles (set): A set of (grid_x, grid_y) tuples representing blocked cells.
        Returns:
            list or None: A list of (grid_x, grid_y) nodes representing the path from
                          start_node to target_node (excluding start_node),
                          or None if no path is found.
        """
        q = collections.deque()
        q.append(start_node)
        
        # parent_map stores (child_node: parent_node) to reconstruct path
        parent_map = {start_node: None}
        
        visited = {start_node}
        
        grid_width, grid_height = self._get_grid_dimensions()

        while q:
            current_node = q.popleft()

            if current_node == target_node:
                # Path found, reconstruct it
                path = []
                while current_node != start_node:
                    path.append(current_node)
                    current_node = parent_map[current_node]
                path.reverse()
                return path

            # Explore neighbors
            for dx_px, dy_px in DIRECTIONS.values(): # Iterate over pixel changes
                neighbor_pixel_x = self._get_pixel_coordinates(*current_node)[0] + dx_px
                neighbor_pixel_y = self._get_pixel_coordinates(*current_node)[1] + dy_px
                
                neighbor_grid_x, neighbor_grid_y = self._get_grid_coordinates(neighbor_pixel_x, neighbor_pixel_y)
                next_node = (neighbor_grid_x, neighbor_grid_y)

                # Check boundaries
                if not (0 <= neighbor_grid_x < grid_width and 0 <= neighbor_grid_y < grid_height):
                    continue

                # Check obstacles and visited
                if next_node not in visited and next_node not in obstacles:
                    visited.add(next_node)
                    parent_map[next_node] = current_node
                    q.append(next_node)
        
        return None # No path found

    def intelligent_agent(self):
        """
        An intelligent agent that uses BFS to find the shortest path to the apple.
        If a path is found, it takes the first step on that path.
        If no path is found, it uses a fallback (e.g., trying to stay alive by moving to safe cells).
        """
        head_pixel_x, head_pixel_y = self.snake.x[0], self.snake.y[0]
        apple_pixel_x, apple_pixel_y = self.apple.x, self.apple.y

        head_grid = self._get_grid_coordinates(head_pixel_x, head_pixel_y)
        apple_grid = self._get_grid_coordinates(apple_pixel_x, apple_pixel_y)

        # Obstacles for BFS: The snake's body (excluding the tail because it will move)
        # and walls are implicitly handled by grid boundary checks.
        # When BFS is run, the snake's tail (self.snake.x[self.snake.length-1], self.snake.y[self.snake.length-1])
        # is considered *free* for the next step, as it will move.
        # This makes the obstacles list more dynamic.
        # For simplicity in this example, let's treat the entire current snake body (excluding tail)
        # as obstacles. A more sophisticated BFS would shift the tail's position dynamically.
        # For a truly "safe" BFS path for snake, consider obstacles as all body segments *except* the tail,
        # which will vacate its spot in the next move.
        
        # A simple obstacle list: all current body parts except the very last one (tail)
        # because the tail will move in the next step, freeing its current position.
        # This is a key nuance for pathfinding in Snake.
        snake_body_obstacles = set()
        for i in range(self.snake.length - 1): # All segments EXCEPT the last (tail)
             snake_body_obstacles.add(self._get_grid_coordinates(self.snake.x[i], self.snake.y[i]))


        path_to_apple = self._bfs(head_grid, apple_grid, snake_body_obstacles)

        if path_to_apple:
            # If a path is found, take the first step on that path
            next_grid_pos = path_to_apple[0]
            
            # Determine direction from current head to next_grid_pos
            next_pixel_x, next_pixel_y = self._get_pixel_coordinates(*next_grid_pos)
            
            dx = next_pixel_x - head_pixel_x
            dy = next_pixel_y - head_pixel_y
            
            chosen_direction = DIRECTION_NAMES.get((dx, dy))

            if chosen_direction:
                # Apply the move using the snake's methods (which handle U-turns implicitly)
                if chosen_direction == 'left':
                    self.snake.move_left()
                elif chosen_direction == 'right':
                    self.snake.move_right()
                elif chosen_direction == 'up':
                    self.snake.move_up()
                elif chosen_direction == 'down':
                    self.snake.move_down()
                return # Agent has made its move

        # Fallback if no path to apple found (or if the chosen path led to an immediate U-turn which should be avoided by BFS anyway)
        # This is where survival instincts come in. Try to move to any safe adjacent cell.
        # The `_take_safe_move` is a good simple fallback.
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
                        if pause == True:
                            self.start_time = time.time()
                        pause = False
                        self.reset()
                    
                    # Manual control for player:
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
                if self.agent_mode == 'utility':
                    self.basic_utility_agent()
                elif self.agent_mode == 'intelligent':
                    self.intelligent_agent()
                # If agent_mode is 'manual', player input from KEYDOWN events will control it.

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