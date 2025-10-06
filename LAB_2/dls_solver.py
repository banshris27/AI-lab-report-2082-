import time
from solver_base import SolverBase, PuzzleState

class DLSSolver(SolverBase):
    """Depth-Limited Search solver for 15-puzzle"""

    def __init__(self, puzzle, depth_limit):
        super().__init__(puzzle)
        self.depth_limit = depth_limit

    def solve(self):
        """Solve the puzzle using Depth-Limited Search (DLS)"""
        start_time = time.time()

        if not self.is_solvable():
            print("Puzzle is not solvable!")
            return False

        if self.initial_state.is_goal(self.board_size):
            print("Puzzle is already solved!")
            return True

        # Initialize frontier (stack) and explored set
        frontier = [(self.initial_state, 0)]  # (state, depth)
        explored = set()

        while frontier:
            # Update max frontier size for statistics
            self.max_frontier_size = max(self.max_frontier_size, len(frontier))

            current_state, depth = frontier.pop()

            # Check if we've explored this state before
            if current_state in explored:
                continue

            explored.add(current_state)
            self.nodes_explored += 1

            if depth >= self.depth_limit:
                continue

            # Get all possible next states
            neighbors = current_state.get_neighbors(self.board_size)

            for neighbor in neighbors:
                if neighbor not in explored:
                    if neighbor.is_goal(self.board_size):
                        # Solution found!
                        self.solution_path = neighbor.path
                        self.solve_time = time.time() - start_time
                        return True

                    frontier.append((neighbor, depth + 1))

        # No solution found within depth limit
        self.solve_time = time.time() - start_time
        return False

# Test function
def test_dls():
    from model import Puzzle

    print("=== DLS Solver Test ===")

    # Create a simple 3x3 puzzle for faster testing
    puzzle = Puzzle(3)
    print("Initial puzzle state:")
    print(puzzle)
    print()

    depth_limit = 20  # Example limit
    solver = DLSSolver(puzzle, depth_limit)

    print("Checking if puzzle is solvable...")
    if solver.is_solvable():
        print(f"Puzzle is solvable! Solving with DLS (limit={depth_limit})...")
        success = solver.solve()
        solver.print_solution()
    else:
        print("Puzzle is not solvable!")

if __name__ == "__main__":
    test_dls()