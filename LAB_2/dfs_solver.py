import time
from solver_base import SolverBase, PuzzleState

class DFSSolver(SolverBase):
    """Depth-First Search solver for 15-puzzle"""

    def solve(self, max_depth=50_000):
        """Solve the puzzle using DFS (with optional max_depth to avoid infinite loops)"""
        start_time = time.time()

        if not self.is_solvable():
            print("Puzzle is not solvable!")
            return False

        if self.initial_state.is_goal(self.board_size):
            print("Puzzle is already solved!")
            return True

        # Initialize stack and explored set
        stack = [self.initial_state]
        explored = set()

        while stack:
            # Update max frontier size for statistics
            self.max_frontier_size = max(self.max_frontier_size, len(stack))

            current_state = stack.pop()

            # Check if we've explored this state before
            if current_state in explored:
                continue

            explored.add(current_state)
            self.nodes_explored += 1

            # Check for max depth (to avoid infinite loops in unsolvable cases)
            if len(current_state.path) > max_depth:
                continue

            # Get all possible next states (reverse order for typical DFS path order)
            neighbors = current_state.get_neighbors(self.board_size)
            for neighbor in reversed(neighbors):
                if neighbor not in explored:
                    if neighbor.is_goal(self.board_size):
                        # Solution found!
                        self.solution_path = neighbor.path
                        self.solve_time = time.time() - start_time
                        return True
                    stack.append(neighbor)

        # No solution found
        self.solve_time = time.time() - start_time
        return False

# Test function
def test_dfs():
    from model import Puzzle

    print("=== DFS Solver Test ===")

    # Create a simple 3x3 puzzle for faster testing
    puzzle = Puzzle(3)
    print("Initial puzzle state:")
    print(puzzle)
    print()

    solver = DFSSolver(puzzle)

    print("Checking if puzzle is solvable...")
    if solver.is_solvable():
        print("Puzzle is solvable! Solving with DFS...")
        success = solver.solve()
        solver.print_solution()
    else:
        print("Puzzle is not solvable!")

if __name__ == "__main__":
    test_dfs()