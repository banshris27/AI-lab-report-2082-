import pygame
from pygame.locals import *
import time
import random
import math
import pickle
import os
import tempfile

# --- Game Configuration Constants ---
SIZE = 40 # Size of each block (snake segment, apple) in pixels
BACKGROUND_COLOR = (110, 110, 5) # A greenish-brown color for fallback background

# --- Q-Learning Parameters ---
Q_TABLE_FILE = 'q_table.pkl'
LEARNING_RATE = 0.1     # Alpha (α)
DISCOUNT_FACTOR = 0.9   # Gamma (γ)
EPSILON = 0.2           # Initial epsilon (ε) for exploration
EPSILON_DECAY_RATE = 0.999 # Decay rate for epsilon per step (per episode)
MIN_EPSILON = 0.01      # Minimum epsilon value

# --- Rewards ---
REWARD_APPLE = 100
REWARD_CRASH = -100
REWARD_MOVE_TOWARDS_APPLE = 1
REWARD_MOVE_AWAY_FROM_APPLE = -1
REWARD_NORMAL_MOVE = -0.1 # Small negative reward to encourage faster play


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
            # Ensure the path is correct relative to where the script is run
            self.image = pygame.image.load("resources/apple.png").convert_alpha()
        except pygame.error:
            print("Warning: 'resources/apple.png' not found. Using a red square as placeholder.")
            self.image = pygame.Surface((SIZE, SIZE))
            self.image.fill((255, 0, 0)) # Fallback to red color

        # Initial position of the apple.
        self.x = 120
        self.y = 120

        # Pre-defined lists of x and y coordinates for apple placement.
        # These are grid coordinates, they will be multiplied by SIZE in self.move()
        self.x_grid_coords =[8, 4, 17, 7, 10, 6, 24, 2, 1, 19, 18, 22, 10, 17, 12, 12, 13, 4, 19, 12, 18, 9, 24, 4, 2, 10, 19, 17, 19, 20]
        self.y_grid_coords =[14, 1, 11, 7, 6, 14, 2, 5, 6, 2, 2, 13, 18, 9, 17, 19, 17, 8, 2, 9, 18, 3, 7, 7, 8, 17, 8, 1, 13, 15]
        self.count = 0 # Counter to index into x_grid_coords and y_grid_coords for apple movement.

    def draw(self):
        """Draws the apple on the parent screen at its current (x, y) coordinates."""
        self.parent_screen.blit(self.image, (self.x, self.y))
        pygame.display.flip() # Update the display to show the newly drawn apple.

    def move(self):
        """
        Moves the apple to the next position defined in x_grid_coords and y_grid_coords.
        It uses the 'count' to cycle through the pre-defined positions.
        """
        # Set apple's position from the pre-defined lists
        self.x = self.x_grid_coords[self.count] * SIZE
        self.y = self.y_grid_coords[self.count] * SIZE
        # Increment count and use modulo to cycle back to 0 after reaching the end of the lists.
        self.count = (self.count + 1) % len(self.x_grid_coords)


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
            self.image = pygame.image.load("resources/block.jpg").convert_alpha()
        except pygame.error:
            print("Warning: 'resources/block.jpg' not found. Using a green square as placeholder.")
            self.image = pygame.Surface((SIZE, SIZE))
            self.image.fill((0, 128, 0)) # Fallback to green color

        self.direction = 'down' # Initial direction of the snake.
        self.best_time = "" # To store the best time recorded for eating an apple.

        self.length = 1 # Initial length of the snake (one block).
        # Lists to store the (x, y) coordinates for each segment of the snake.
        self.x = [SIZE] # Initial x-coordinate of the head (40, 40 grid position 1,1)
        self.y = [SIZE] # Initial y-coordinate of the head.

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

        self.draw() # Redraw the snake after moving.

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
        self.surface = pygame.display.set_mode((1000, 800))
        # Initial background fill (this will be overwritten by the background image later).
        self.surface.fill(BACKGROUND_COLOR)

        # Create instances of the Snake and Apple classes, passing the game surface.
        self.snake = Snake(self.surface)
        self.snake.draw() # Draw the snake's initial position.
        self.apple = Apple(self.surface)
        self.apple.draw() # Draw the apple's initial position.

        self.elapsed_time = "" # Stores the formatted total elapsed time when the game ends.

        self.game_speed = 0.1 # Slower for Q-learning initially to observe behavior (can be faster for training)
        self.start_time = time.time() # Records the timestamp when the current game session starts

        # --- Q-Learning specific attributes ---
        self.q_table = self._load_q_table()
        self.epsilon = EPSILON
        self.previous_state = None
        self.previous_action = None
        self.previous_reward = 0
        self.actions = ['up', 'down', 'left', 'right'] # All possible actions

    def play_background_music(self):
        """Loads and plays background music in an infinite loop."""
        try:
            pygame.mixer.music.load('resources/bg_music_1.mp3')
            pygame.mixer.music.play(-1, 0) # -1 means loop indefinitely, 0 is the starting position.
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
        self.snake = Snake(self.surface) # Recreate a new snake.
        self.apple = Apple(self.surface) # Recreate a new apple.
        self.elapsed_time = "" # Clear elapsed time.
        self.snake.best_time = "" # Clear best time for eating an apple.
        self.start_time = time.time() # Reset the start time for the new game.
        self._reset_q_learning_vars() # Reset Q-learning variables for new episode

    def _reset_q_learning_vars(self):
        """Resets variables used for Q-learning for a new episode."""
        self.previous_state = None
        self.previous_action = None
        self.previous_reward = 0
        # Decay epsilon slightly over games, but ensure it doesn't go below MIN_EPSILON
        self.epsilon = max(MIN_EPSILON, self.epsilon * EPSILON_DECAY_RATE)
        print(f"Episode ended. New Epsilon: {self.epsilon:.4f}. Current Q-table states: {len(self.q_table)}")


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
        screen_width, screen_height = self.surface.get_width(), self.surface.get_height()

        # Check collision with left or right wall.
        if head_x < 0 or head_x >= screen_width:
            return True
        # Check collision with top or bottom wall.
        if head_y < 0 or head_y >= screen_height:
            return True
        return False

    def render_background(self):
        """Loads and blits the background image onto the game surface."""
        try:
            bg = pygame.image.load("resources/background.jpg").convert()
            # It's good practice to scale the background if it doesn't match the screen size exactly:
            # bg = pygame.transform.scale(bg, (self.surface.get_width(), self.surface.get_height()))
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
        self.snake.walk() # Update and draw the snake's new position.
        self.apple.draw() # Draw the apple.
        self.display_score() # Display the current score.
        self.display_time(False) # Display the elapsed time (False indicates not for scoring time).
        pygame.display.flip() # Update the entire screen to show all drawn elements.

        current_reward = REWARD_NORMAL_MOVE # Default reward for moving

        # Snake eating apple scenario.
        if self.is_collision(self.snake.x[0], self.snake.y[0], self.apple.x, self.apple.y):
            self.display_time(True) # Capture the time at which this apple was eaten.
            self.play_sound("ding") # Play ding sound.
            self.snake.increase_length() # Increase snake's length.
            # Decrease game speed every 5 apples eaten to increase difficulty.
            self.game_speed = (self.game_speed - 0.005) if (self.snake.length - 1) % 5 == 0 and self.game_speed > 0.05 else self.game_speed
            self.apple.move() # Move apple to a new location.
            current_reward = REWARD_APPLE
        else:
            # Reward for moving towards/away from apple
            # The snake.x[1], snake.y[1] would be the *previous* head position after snake.walk() moves segments
            if self.snake.length > 1:
                old_head_x, old_head_y = self.snake.x[1], self.snake.y[1]
            else: # If snake length is 1, there's no 'previous' segment, use current head as old
                old_head_x, old_head_y = self.snake.x[0], self.snake.y[0]
            
            current_head_x, current_head_y = self.snake.x[0], self.snake.y[0]
            
            old_distance = self._calculate_distance(old_head_x, old_head_y, self.apple.x, self.apple.y)
            new_distance = self._calculate_distance(current_head_x, current_head_y, self.apple.x, self.apple.y)

            if new_distance < old_distance:
                current_reward += REWARD_MOVE_TOWARDS_APPLE
            elif new_distance > old_distance:
                current_reward += REWARD_MOVE_AWAY_FROM_APPLE
        
        # Store the current reward (for the action just taken) to be used in the next Q-learning update
        self.previous_reward = current_reward

        # Check for game over conditions after calculating rewards for the current step
        if self.self_collision():
            self.play_sound('crash') # Play crash sound.
            self.previous_reward = REWARD_CRASH # Override reward for crashing
            raise Exception("Collision Occurred") # Raise an exception to trigger game over.

        if self.check_wall_collision():
            self.play_sound('crash') # Play crash sound.
            self.previous_reward = REWARD_CRASH # Override reward for crashing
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
        line1 = font.render(f"Last Apple Time = {self.snake.best_time}", True, (255, 255, 255))
        self.surface.blit(line1, (250, 400))
        line1 = font.render(f"Total Game Time = {self.elapsed_time}", True, (255, 255, 255))
        self.surface.blit(line1, (250, 450))
        line2 = font.render("To play again press Enter. To exit press Escape!", True, (255, 255, 255))
        self.surface.blit(line2, (200, 550))

        pygame.mixer.music.pause() # Pause background music when game is over.
        pygame.display.flip() # Update the screen to show the game over text.
        
        self._save_q_table() # Save the Q-table when game is over (crash or quit)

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
            return True # Collides with wall

        # Check self-collision against existing body segments (excluding current head)
        # We need to consider that the tail will move out of its current position.
        # So, we check against all body segments *except* the last one (tail) if length > 1.
        # If length is 1, there's only a head, no body to collide with.
        
        # This range effectively covers all body segments that *will not* move out of the way.
        for i in range(self.snake.length - 1): # Exclude the very last segment (tail)
             if self.is_collision(next_head_x, next_head_y, self.snake.x[i], self.snake.y[i]):
                 return True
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
    
    def _get_state(self):
        """
        Defines the current state of the game for the Q-learning agent.
        State: (danger_up, danger_down, danger_left, danger_right, apple_x_dir, apple_y_dir)
        danger_*: 1 if moving in that direction causes collision, 0 otherwise.
        apple_*_dir: -1 (left/up), 0 (aligned), 1 (right/down)
        """
        head_x, head_y = self.snake.x[0], self.snake.y[0]
        apple_x, apple_y = self.apple.x, self.apple.y

        # Danger in immediate directions
        danger_up = 1 if self._is_potential_move_colliding(head_x, head_y - SIZE) else 0
        danger_down = 1 if self._is_potential_move_colliding(head_x, head_y + SIZE) else 0
        danger_left = 1 if self._is_potential_move_colliding(head_x - SIZE, head_y) else 0
        danger_right = 1 if self._is_potential_move_colliding(head_x + SIZE, head_y) else 0

        # Apple direction relative to head
        apple_x_dir = 0
        if apple_x < head_x:
            apple_x_dir = -1  # Apple is to the left
        elif apple_x > head_x:
            apple_x_dir = 1   # Apple is to the right

        apple_y_dir = 0
        if apple_y < head_y:
            apple_y_dir = -1  # Apple is above
        elif apple_y > head_y:
            apple_y_dir = 1   # Apple is below
        
        return (danger_up, danger_down, danger_left, danger_right, apple_x_dir, apple_y_dir)

    def _initialize_state_actions(self, state):
        """
        Ensures a state exists in the Q-table with all defined actions initialized to 0.0.
        """
        if state not in self.q_table:
            self.q_table[state] = {action: 0.0 for action in self.actions}
        else:
            # Ensure all possible actions are initialized for this state
            for action in self.actions:
                if action not in self.q_table[state]:
                    self.q_table[state][action] = 0.0

    def _choose_action(self, state):
        """
        Chooses an action based on epsilon-greedy policy.
        """
        self._initialize_state_actions(state) # Ensure state and its actions are in Q-table

        if random.uniform(0, 1) < self.epsilon:
            # Exploration: choose a random action
            return random.choice(self.actions)
        else:
            # Exploitation: choose action with highest Q-value for current state,
            # filtering out immediate suicidal moves (wall/self collision) and U-turns.
            
            q_values = self.q_table[state]
            max_q = -float('inf')
            best_actions = []

            # Filter for actions that are not immediate U-turns and are not immediately suicidal
            viable_exploitation_actions = []
            for action in self.actions:
                # Prevent immediate U-turns
                if (action == 'left' and self.snake.direction == 'right') or \
                   (action == 'right' and self.snake.direction == 'left') or \
                   (action == 'up' and self.snake.direction == 'down') or \
                   (action == 'down' and self.snake.direction == 'up'):
                    continue
                
                # Check if potential move is immediately safe (prevents exploiting into known crash)
                next_x, next_y = self._get_potential_head(action)
                if self._is_potential_move_colliding(next_x, next_y):
                    continue # This action is dangerous, do not pick for exploitation

                viable_exploitation_actions.append(action)
            
            if not viable_exploitation_actions:
                # If all seemingly "safe" exploitation moves are still blocked,
                # the agent is effectively trapped or in a very difficult state.
                # As a last resort, choose a random action from ALL actions,
                # even if potentially suicidal, to force movement and potentially learn.
                # For now, let's just pick a random direction if all viable paths are blocked.
                # This could be improved with more advanced "escape" logic.
                # print(f"Warning: Agent trapped in state {state}, no safe exploitation moves. Choosing random action.")
                return random.choice(self.actions) # Force a move to avoid infinite loop

            # From the viable and safe actions, choose the one with the max Q-value
            for action in viable_exploitation_actions:
                q_val = q_values.get(action, 0.0) # Use .get with default 0.0 for safety
                if q_val > max_q:
                    max_q = q_val
                    best_actions = [action]
                elif q_val == max_q:
                    best_actions.append(action)
            
            return random.choice(best_actions) # Choose randomly among equally good actions


    def _update_q_value(self, state, action, reward, next_state):
        """
        Updates the Q-value for a given state-action pair using the Q-learning formula.
        """
        # Ensure current state and next state are in Q-table with all actions initialized
        self._initialize_state_actions(state)
        self._initialize_state_actions(next_state)

        current_q = self.q_table[state][action]
        
        # Calculate max Q-value for the next state, considering all possible actions from that state.
        # The 'danger' in the state representation already helps the agent avoid future crashes.
        max_future_q = 0.0
        if next_state is not None: # Ensure next_state is not a terminal state (already captured by reward)
            # Find the max Q-value among all possible actions in the next state.
            # We use .get(action, 0.0) to handle cases where an action might not be explicitly in the dict yet.
            max_future_q = max(self.q_table[next_state].get(a, 0.0) for a in self.actions)

        # Q-learning formula
        new_q = current_q + LEARNING_RATE * (reward + DISCOUNT_FACTOR * max_future_q - current_q)
        self.q_table[state][action] = new_q
    
    def _save_q_table(self):
        """Saves the Q-table to a file using atomic write for robustness."""
        temp_file_path = None
        try:
            # Create a temporary file in the same directory as the target Q_TABLE_FILE
            # mkstemp ensures a unique file name and opens it.
            temp_fd, temp_file_path = tempfile.mkstemp(dir=os.path.dirname(Q_TABLE_FILE), suffix='.tmp_qtable')
            
            # Open the temporary file using its file descriptor in binary write mode
            with os.fdopen(temp_fd, 'wb') as f:
                pickle.dump(self.q_table, f)
            
            # If the dump is successful, atomically replace the old file with the new one
            os.replace(temp_file_path, Q_TABLE_FILE)
            # print(f"Q-table saved to {Q_TABLE_FILE}. States: {len(self.q_table)}.")
        except Exception as e:
            print(f"Error saving Q-table to {Q_TABLE_FILE}: {e}")
        finally:
            # Ensure the temporary file is removed if it still exists (e.g., if an error occurred
            # before os.replace, or if mkstemp failed but returned a path)
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except OSError as e:
                    print(f"Error cleaning up temporary file {temp_file_path}: {e}")


    def _load_q_table(self):
        """Loads the Q-table from a file, or returns an empty dict if not found or corrupted."""
        print(f"Attempting to load Q-table from: {Q_TABLE_FILE}")
        if os.path.exists(Q_TABLE_FILE):
            # print(f"File {Q_TABLE_FILE} found. Attempting to load...")
            try:
                with open(Q_TABLE_FILE, 'rb') as f:
                    q_table = pickle.load(f)
                    print(f"Q-table loaded successfully. States: {len(q_table)}.")
                    return q_table
            except (EOFError, pickle.UnpicklingError) as e:
                print(f"Error loading Q-table (corrupted or incomplete file?): {e}. Deleting corrupted file and starting new Q-table.")
                if os.path.exists(Q_TABLE_FILE):
                    os.remove(Q_TABLE_FILE) # Delete the corrupted file
                return {}
            except Exception as e:
                print(f"Unexpected error loading Q-table from {Q_TABLE_FILE}: {e}. Deleting file and starting new Q-table.")
                if os.path.exists(Q_TABLE_FILE):
                    os.remove(Q_TABLE_FILE) # Delete the problematic file
                return {}
        else:
            print(f"No Q-table file found at {Q_TABLE_FILE}. Starting with an empty Q-table.")
            return {}

    def q_learning_agent(self):
        """
        The Q-learning agent's decision-making logic for one step.
        """
        current_state = self._get_state()

        # Perform Q-value update for the *previous* state-action pair
        # This update occurs *before* choosing the next action
        if self.previous_state is not None and self.previous_action is not None:
            # The reward for the previous action is already stored in self.previous_reward
            self._update_q_value(self.previous_state, self.previous_action, self.previous_reward, current_state)
        
        # Choose the next action based on the current state and epsilon-greedy policy
        chosen_action = self._choose_action(current_state)

        # Store current state and chosen action for the *next* update step
        self.previous_state = current_state
        self.previous_action = chosen_action

        # Apply the chosen action to the snake by setting its direction
        if chosen_action == 'left':
            self.snake.move_left()
        elif chosen_action == 'right':
            self.snake.move_right()
        elif chosen_action == 'up':
            self.snake.move_up()
        elif chosen_action == 'down':
            self.snake.move_down()


    def run(self):
        """
        The main game loop. Handles events, updates game state, and controls game flow.
        """
        running = True # Controls if the game window is open.
        pause = False # Controls if the game logic is paused.

        while running:
            # Event handling loop: processes user inputs (keyboard, window close).
            for event in pygame.event.get():
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE: # Press Escape to quit
                        running = False
                    if event.key == K_RETURN: # Press Enter to unpause/restart
                        pause = False
                        pygame.mixer.music.unpause()
                        # If a game was over, reset when Enter is pressed
                        if self.snake.length == 1 and not (self.snake.x[0] == SIZE and self.snake.y[0] == SIZE):
                            # This condition is a simple check to see if a game restart is needed.
                            # It implies the snake is in its initial state but game was over.
                            self.reset()
                elif event.type == QUIT: # Click the window's close button
                    running = False

            if not pause:
                try:
                    # AI Agent's decision-making and action
                    self.q_learning_agent() # Agent decides its next move (sets snake.direction)

                    # Advance one step in the game
                    self.play()

                except Exception as e:
                    # Game over condition (collision)
                    print(f"Game Over: {e}. Final score: {self.snake.length - 1}")
                    pause = True # Pause the game and show game over screen
                    self.show_game_over() # This also calls _save_q_table()
                    # No explicit reset() call here. The reset() is triggered by K_RETURN.

            # Control the game speed (frame rate for the snake's movement)
            time.sleep(self.game_speed)

        # Before exiting the program, ensure the Q-table is saved one last time
        # in case the loop exited due to K_ESCAPE or QUIT.
        self._save_q_table()
        pygame.quit() # Uninitialize all Pygame modules


# --- Main execution block ---
if __name__ == '__main__':
    game = Game()
    game.run()