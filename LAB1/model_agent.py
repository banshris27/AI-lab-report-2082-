import pygame # Core Pygame library for game development
from pygame.locals import * # Import common Pygame constants (e.g., K_LEFT, QUIT)
import time # For time-related functions like sleep and tracking elapsed time
import random # For generating random numbers (e.g., apple position, agent movement)
from datetime import datetime # Although not used for elapsed time, imported for general time needs
import math # For calculating Euclidean distance

# --- Game Configuration Constants ---
SIZE = 40 # Size of each block (snake segment, apple) in pixels
BACKGROUND_COLOR = (110, 110, 5) # A greenish-brown color for fallback background
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800

# File paths for resources (improved by using constants)
APPLE_IMAGE_PATH = "resources/apple.png"
BLOCK_IMAGE_PATH = "resources/block.jpg"
BG_MUSIC_PATH = "resources/bg_music_1.mp3"
CRASH_SOUND_PATH = "resources/crash.mp3"
DING_SOUND_PATH = "resources/ding.mp3"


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
        # Load the apple image. Includes basic error handling for missing image.
        try:
            self.image = pygame.image.load(APPLE_IMAGE_PATH).convert_alpha()
        except pygame.error:
            print(f"Warning: '{APPLE_IMAGE_PATH}' not found. Using a red square as placeholder.")
            self.image = pygame.Surface((SIZE, SIZE))
            self.image.fill((255, 0, 0)) # Fallback to red color

        # Initial position of the apple.
        # These will be immediately overwritten by the lists in the next lines.
        self.x = 120
        self.y = 120

        # Pre-defined lists of x and y coordinates for apple placement.
        # These are pixel coordinates, not grid indices, as they are used directly with blit.
        self.x_list =[320, 160, 680, 280, 400, 240, 960, 80, 40, 760, 720, 880, 400, 680, 480, 480, 520, 160, 760, 480, 720, 360, 960, 160, 80, 400, 760, 680, 760, 800]
        self.y_list =[560, 40, 440, 280, 240, 560, 80, 200, 240, 80, 80, 520, 720, 360, 680, 760, 680, 320, 80, 360, 720, 120, 280, 280, 320, 680, 320, 40, 520, 600]
        self.count = 0 # Counter to index into x_list and y_list for apple movement.

    def draw(self):
        """Draws the apple on the parent screen at its current (x, y) coordinates."""
        self.parent_screen.blit(self.image, (self.x, self.y))
        # REMOVED: pygame.display.flip() from here. It should only be in Game.play()
        # pygame.display.flip() # <-- THIS WAS THE PROBLEM

    def move(self):
        """
        Moves the apple to the next position defined in x_list and y_list.
        It uses the 'count' to cycle through the pre-defined positions.
        """
        # Set apple's position from the pre-defined lists
        self.x = self.x_list[self.count]
        self.y = self.y_list[self.count]
        # Increment count and use modulo to cycle back to 0 after reaching the end of the lists.
        self.count = (self.count + 1) % len(self.x_list) # Assumes x_list and y_list have same length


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
        # Load the snake block image. Includes basic error handling for missing image.
        try:
            self.image = pygame.image.load(BLOCK_IMAGE_PATH).convert_alpha()
        except pygame.error:
            print(f"Warning: '{BLOCK_IMAGE_PATH}' not found. Using a green square as placeholder.")
            self.image = pygame.Surface((SIZE, SIZE))
            self.image.fill((0, 128, 0)) # Fallback to green color

        self.direction = 'down' # Initial direction of the snake.
        self.best_time = "" # To store the best time recorded for eating an apple.

        self.length = 1 # Initial length of the snake (one block).
        # Lists to store the (x, y) coordinates for each segment of the snake.
        self.x = [40] # Initial x-coordinate of the head.
        self.y = [40] # Initial y-coordinate of the head.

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
        # Move body segments: starting from the tail, each segment takes the position of the one in front of it.
        for i in range(self.length - 1, 0, -1):
            self.x[i] = self.x[i-1]
            self.y[i] = self.y[i-1]

        # Update head position based on current direction.
        if self.direction == 'left':
            self.x[0] -= SIZE
        elif self.direction == 'right':
            self.x[0] += SIZE
        elif self.direction == 'up':
            self.y[0] -= SIZE
        elif self.direction == 'down':
            self.y[0] += SIZE

        # self.draw() # This was removed correctly earlier.

    def draw(self):
        """Draws all segments of the snake on the parent screen."""
        for i in range(self.length):
            self.parent_screen.blit(self.image, (self.x[i], self.y[i]))
        # Note: pygame.display.flip() is called in the Game class's play method
        # to ensure all elements are drawn before updating the screen.

    def increase_length(self):
        """
        Increases the snake's length by adding a new segment.
        The actual position of the new segment will be set in the next walk cycle.
        """
        self.length += 1
        # Append dummy positions; these will be updated by the walk method next frame.
        self.x.append(-1)
        self.y.append(-1)


class Game:
    """
    Manages the overall game logic, including initialization,
    game loop, score, time, and collision detection.
    """
    def __init__(self):
        """Initializes the Pygame environment and game components."""
        pygame.init() # Initialize all the Pygame modules.
        pygame.display.set_caption("Codebasics Snake And Apple Game") # Set the window title.

        pygame.mixer.init() # Initialize the mixer for sound playback.
        self.play_background_music() # Start playing background music when the game initializes.

        # Set up the display surface (game window) with a resolution of 1000x800 pixels.
        self.surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        # Initial background fill (this will be overwritten by the background image later).
        self.surface.fill(BACKGROUND_COLOR)

        # Create instances of the Snake and Apple classes, passing the game surface.
        self.snake = Snake(self.surface)
        self.snake.draw() # Draw the snake's initial position.
        self.apple = Apple(self.surface)
        self.apple.draw() # Draw the apple's initial position.

        self.elapsed_time = "" # Stores the formatted total elapsed time when the game ends.

        self.game_speed = 0.30 # Controls how fast the snake moves (lower value = faster).
        self.start_time = time.time() # Records the timestamp when the current game session starts.

    def play_background_music(self):
        """Loads and plays background music in an infinite loop."""
        try:
            pygame.mixer.music.load(BG_MUSIC_PATH)
            pygame.mixer.music.play(-1, 0) # -1 means loop indefinitely, 0 is the starting position.
        except pygame.error:
            print(f"Warning: '{BG_MUSIC_PATH}' not found. Background music will not play.")

    def play_sound(self, sound_name):
        """
        Plays a specific sound effect based on its name.
        Args:
            sound_name (str): The name of the sound ('crash' or 'ding').
        """
        sound = None
        try:
            if sound_name == "crash":
                sound = pygame.mixer.Sound(CRASH_SOUND_PATH)
            elif sound_name == 'ding':
                sound = pygame.mixer.Sound(DING_SOUND_PATH)

            if sound:
                pygame.mixer.Sound.play(sound)
        except pygame.error:
            print(f"Warning: 'resources/{sound_name}.mp3' not found. Sound effect will not play.")

    def reset(self):
        """Resets the game state for a new round after game over."""
        self.snake = Snake(self.surface) # Recreate a new snake.
        self.apple = Apple(self.surface) # Recreate a new apple.
        self.elapsed_time = "" # Clear elapsed time.
        self.snake.best_time = "" # Clear best time for eating an apple.
        self.start_time = time.time() # Reset the start time for the new game.

    def is_collision(self, x1, y1, x2, y2):
        """
        Checks for collision between two square objects.
        Args:
            x1, y1 (int): Coordinates (top-left) of the first object.
            x2, y2 (int): Coordinates (top-left) of the second object.
        Returns:
            bool: True if collision occurs, False otherwise.
        """
        # Checks if the bounding boxes overlap using the SIZE constant.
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
        # Start checking from the 4th segment (index 3) to avoid collision with
        # the immediate segments after a turn, which is typical for snake games.
        for i in range(3, self.snake.length):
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
        
        # Check collision with left or right wall.
        if head_x < 0 or head_x >= SCREEN_WIDTH:
            return True
        # Check collision with top or bottom wall.
        if head_y < 0 or head_y >= SCREEN_HEIGHT:
            return True
        return False

    def render_background(self):
        """Loads and blits the background image onto the game surface."""
        try:
            bg = pygame.image.load("resources/background.jpg").convert()
            # Scale background to screen size for robustness
            bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
            self.surface.blit(bg, (0,0))
        except pygame.error:
            print("Warning: 'resources/background.jpg' not found. Using solid background color.")
            self.surface.fill(BACKGROUND_COLOR) # Fallback to solid color if image is missing.

    def play(self):
        """
        Performs one full step of the game:
        1. Renders the background, snake, and apple.
        2. Updates and displays score and time.
        3. Checks for eating apple, self-collision, and wall collision.
        """
        self.render_background() # Draw the game background.
        self.snake.walk() # Update snake's new position.
        self.snake.draw() # Draw the snake onto the surface.
        self.apple.draw() # Draw the apple onto the surface. (Its flip() was removed)
        self.display_score() # Display the current score.
        self.display_time(False) # Display the elapsed time (False indicates not for scoring time).
        pygame.display.flip() # Update the entire screen to show all drawn elements AT ONCE.

        # Snake eating apple scenario.
        if self.is_collision(self.snake.x[0], self.snake.y[0], self.apple.x, self.apple.y):
            self.display_time(True) # Capture the time at which this apple was eaten.
            self.play_sound("ding") # Play ding sound.
            self.snake.increase_length() # Increase snake's length.
            # Decrease game speed every 5 apples eaten to increase difficulty.
            # Ensure game_speed doesn't go below a reasonable minimum (e.g., 0.05)
            new_speed = self.game_speed - 0.04
            self.game_speed = max(0.05, new_speed) if (self.snake.length) % 5 == 0 else self.game_speed
            self.apple.move() # Move apple to a new location.

        # Snake colliding with itself.
        if self.self_collision():
            self.play_sound('crash') # Play crash sound.
            raise Exception("Collision Occurred") # Raise an exception to trigger game over.

        # Snake colliding with wall.
        if self.check_wall_collision():
            self.play_sound('crash') # Play crash sound.
            raise Exception("Wall Collision!") # Raise an exception to trigger game over.

    def display_score(self):
        """Renders and displays the current score on the screen."""
        font = pygame.font.SysFont('arial',30) # Define font and size.
        # Score is snake's length minus 1, assuming initial length 1.
        score_text = font.render(f"Score: {self.snake.length - 1}", True, (200,200,200)) # (True for antialiasing, color)
        self.surface.blit(score_text,(850,10)) # Position the score text in the top-right.

    def display_time(self, score_t=False):
        """
        Renders and displays the elapsed time on the screen.
        Args:
            score_t (bool): If True, captures the current elapsed time as the 'best_time'
                            (time to eat an apple).
        """
        font = pygame.font.SysFont('arial', 30)
        elapsed_seconds = int(time.time() - self.start_time) # Calculate elapsed time in seconds.
        minutes = elapsed_seconds // 60
        seconds = elapsed_seconds % 60
        time_string = f"{minutes:02d}:{seconds:02d}" # Format time as MM:SS (e.g., 01:05).
        self.elapsed_time = time_string # Store the total elapsed time.

        if score_t:
            self.snake.best_time = time_string # Update best_time when an apple is eaten.

        time_text = font.render(f"Time: {time_string}", True, (200, 200, 200))
        self.surface.blit(time_text, (10, 10)) # Position the time text in the top-left.

    def show_game_over(self, message="Game Over!"):
        """
        Displays the game over screen with the final score, best apple eating time,
        total game time, and instructions to restart/exit.
        """
        self.render_background() # Redraw background for the game over screen.
        font = pygame.font.SysFont('arial', 30)

        # Display game over messages and scores.
        line1 = font.render(f"Game is over! ", True, (255, 255, 255))
        self.surface.blit(line1, (200, 200))
        line1 = font.render(f"Your score = {self.snake.length - 1}", True, (255, 255, 255))
        self.surface.blit(line1, (250, 350))
        line1 = font.render(f"Last Apple Time = {self.snake.best_time}", True, (255, 255, 255)) # Corrected text
        self.surface.blit(line1, (250, 400))
        line1 = font.render(f"Total Game Time = {self.elapsed_time}", True, (255, 255, 255))
        self.surface.blit(line1, (250, 450))
        line2 = font.render("To play again press Enter. To exit press Escape!", True, (255, 255, 255))
        self.surface.blit(line2, (200, 550))

        pygame.mixer.music.pause() # Pause background music when game is over.
        pygame.display.flip() # Update the screen to show the game over text.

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
        # Check wall collision
        if not (0 <= next_head_x < SCREEN_WIDTH and 0 <= next_head_y < SCREEN_HEIGHT):
            return True # Collides with wall

        # Check self-collision against existing body segments.
        # When predicting a move, the snake's body shifts.
        # The segment at `self.snake.x[i], self.snake.y[i]` will move to `self.snake.x[i-1], self.snake.y[i-1]`.
        # The last segment (`self.snake.length - 1`) moves out of the way.
        # So, we check collision against segments from index 1 up to `self.snake.length - 2` (if length >= 2).
        # This is because the tail will move, freeing up its spot.
        # If the snake is length 1 (just a head), there's no body to collide with.
        # If length is 2 or 3, it's safer to avoid self-collision checks for very short snakes
        # for a reflex agent, as it can sometimes trap itself. The main game's collision
        # detection (range 3, self.snake.length) handles the minimum length before self-collision.
        # For agent's prediction, check against all current body segments EXCEPT the head (index 0)
        # and EXCEPT the tail (index self.snake.length - 1), because the tail will move.
        
        # A more robust check: iterate through all *current* body segments.
        # If the potential head position is the *current* position of any body segment
        # AND that body segment is NOT the tail (which is about to move out of the way).
        for i in range(1, self.snake.length):
            # If the snake is about to grow, the tail will not move out, but duplicate.
            # However, our increase_length appends dummy positions first,
            # so the model can assume the tail moves out of the way for collision prediction.
            # The game loop then updates the real positions.
            
            # The *only* exception for self-collision check for the agent's prediction
            # is if the potential head lands exactly on the *current* tail position.
            # In that case, the tail would have moved out, so it's not a collision.
            if i == self.snake.length - 1 and \
               next_head_x == self.snake.x[i] and next_head_y == self.snake.y[i]:
                continue # The tail will move, so this is not a collision.

            if self.is_collision(next_head_x, next_head_y, self.snake.x[i], self.snake.y[i]):
                return True # Collides with self (body)

        return False # No collision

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

    def model_based_reflex_agent(self):
        """
        An agent that uses a simple internal model to choose its next move.
        It prioritizes moving towards the apple while avoiding immediate collisions
        (walls or self-collision).
        """
        current_head_x, current_head_y = self.snake.x[0], self.snake.y[0]
        apple_x, apple_y = self.apple.x, self.apple.y

        # Possible directions and their corresponding snake class methods
        directions = {
            'up': self.snake.move_up,
            'down': self.snake.move_down,
            'left': self.snake.move_left,
            'right': self.snake.move_right
        }

        # Store valid moves and their distances to the apple
        safe_moves = [] # List of (direction_name, predicted_next_x, predicted_next_y, distance_to_apple)

        for direction_name, move_method in directions.items():
            # Get potential head position *without actually moving the snake*
            next_head_x, next_head_y = self._get_potential_head(direction_name)

            # Check if this potential move would cause a collision (using the internal model)
            if not self._is_potential_move_colliding(next_head_x, next_head_y):
                # Also, ensure no immediate U-turn (snake class handles this anyway for player,
                # but good for agent to respect it)
                can_make_move = True
                if direction_name == 'left' and self.snake.direction == 'right': can_make_move = False
                if direction_name == 'right' and self.snake.direction == 'left': can_make_move = False
                if direction_name == 'up' and self.snake.direction == 'down': can_make_move = False
                if direction_name == 'down' and self.snake.direction == 'up': can_make_move = False

                if can_make_move:
                    distance = self._calculate_distance(next_head_x, next_head_y, apple_x, apple_y)
                    safe_moves.append((direction_name, next_head_x, next_head_y, distance))

        # Decision-making process:
        if safe_moves:
            # Sort safe moves by distance to the apple (ascending)
            safe_moves.sort(key=lambda x: x[3])

            # Find all moves that have the minimum distance
            min_dist = safe_moves[0][3]
            best_options = [move for move in safe_moves if move[3] == min_dist]

            # Choose one of the best options randomly to add variability and avoid deterministic loops
            chosen_direction_name, _, _, _ = random.choice(best_options)

            # Apply the chosen move
            if chosen_direction_name == 'up':
                self.snake.move_up()
            elif chosen_direction_name == 'down':
                self.snake.move_down()
            elif chosen_direction_name == 'left':
                self.snake.move_left()
            elif chosen_direction_name == 'right':
                self.snake.move_right()
        else:
            # If no safe moves are found, the agent is trapped.
            # It will likely hit a wall or itself on the next 'play' call anyway.
            pass # No action, let the game loop continue and detect inevitable collision


    def run(self):
        """
        The main game loop. Handles events, updates game state, and controls game flow.
        """
        running = True # Controls if the game window is open.
        pause = False # Controls if the game logic is paused.

        while running:
            # Event handling loop: processes user inputs (keyboard, window close).
            for event in pygame.event.get():
                if event.type == KEYDOWN: # A key has been pressed.
                    if event.key == K_ESCAPE:
                        running = False # Set running to False to exit the game loop.

                    if event.key == K_RETURN: # Enter key pressed.
                        pygame.mixer.music.unpause() # Resume background music.
                        if pause == True: # If game was paused (after game over).
                            self.start_time = time.time() # Reset game start time.
                        pause = False # Unpause the game.
                        self.reset() # Reset the game state for a new round.

                    # Manual control for player (if agent is not active)
                    if not pause: # Only allow snake movement if the game is not paused.
                        # REMOVE OR COMMENT OUT THESE LINES TO LET THE AGENT TAKE CONTROL
                        # if event.key == K_LEFT:
                        #     self.snake.move_left()
                        # elif event.key == K_RIGHT:
                        #     self.snake.move_right()
                        # elif event.key == K_UP:
                        #     self.snake.move_up()
                        # elif event.key == K_DOWN:
                        #     self.snake.move_down()
                        pass # No manual control if agent is active

                elif event.type == QUIT: # User clicked the window close button (X).
                    running = False # Exit the game loop.

            # Agent movement control: Uncomment one of the lines below to activate an agent.
            if not pause:
                # self.random_agent() # Activate the random agent
                # self.simple_agent() # Activate the simple, greedy agent (provided in previous response)
                self.model_based_reflex_agent() # Activate the model-based reflex agent

            # Game logic and rendering executed only if the game is not paused.
            try:
                if not pause:
                    self.play() # Execute one frame of the game (move snake, check collisions, draw).
            except Exception as e:
                # Catch exceptions raised during play (e.g., "Collision Occurred", "Wall Collision!").
                self.show_game_over(str(e)) # Display the specific game over message.
                pause = True # Pause the game after game over.

            # Control game speed using time.sleep().
            # Lower `self.game_speed` value means faster game updates.
            time.sleep(self.game_speed)


# Entry point of the game application.
if __name__ == '__main__':
    game = Game() # Create a Game object.
    game.run() # Start the main game loop.