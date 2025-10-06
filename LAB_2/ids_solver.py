import time
from solver_base import SolverBase, PuzzleState

class IDSSolver(SolverBase):
    """Iterative Deepening Search solver for 15-puzzle"""

    def __init__(self, puzzle, max_depth):
        super().__init__(puzzle)
        self.max_depth = max_depth

    def solve(self):
        """Solve the puzzle using IDS (Iterative Deepening Search)"""
        start_time = time.time()

        if not self.is_solvable():
            print("Puzzle is not solvable!")
            return False

        if self.initial_state.is_goal(self.board_size):
            print("Puzzle is already solved!")
            return True

        for depth_limit in range(1, self.max_depth + 1):
            result = self._dls(self.initial_state, depth_limit)
            if result:
                self.solve_time = time.time() - start_time
                return True

        self.solve_time = time.time() - start_time
        return False

    def _dls(self, state, depth_limit):
        """Depth-Limited Search used by IDS"""
        stack = [(state, 0)]
        explored = set()

        while stack:
            current_state, depth = stack.pop()

            # Update max frontier size for statistics
            self.max_frontier_size = max(self.max_frontier_size, len(stack))

            if current_state in explored:
                continue

            explored.add(current_state)
            self.nodes_explored += 1

            if current_state.is_goal(self.board_size):
                self.solution_path = current_state.path
                return True

            if depth < depth_limit:
                neighbors = current_state.get_neighbors(self.board_size)
                for neighbor in neighbors:
                    if neighbor not in explored:
                        stack.append((neighbor, depth + 1))
        return False

# Test function
def test_ids():
    from model import Puzzle

    print("=== IDS Solver Test ===")

    # Create a simple 3x3 puzzle for faster testing
    puzzle = Puzzle(3)
    print("Initial puzzle state:")
    print(puzzle)
    print()

    max_depth = 20  # Example limit
    solver = IDSSolver(puzzle, max_depth)

    print("Checking if puzzle is solvable...")
    if solver.is_solvable():
        print(f"Puzzle is solvable! Solving with IDS (max depth={max_depth})...")
        success = solver.solve()
        solver.print_solution()
    else:
        print("Puzzle is not solvable!")

if __name__ == "__main__":
    test_ids()