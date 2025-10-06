import time
import heapq
from solver_base import SolverBase, PuzzleState

class GBFSSolver(SolverBase):
    """Greedy Best-First Search solver for 15-puzzle"""

    def heuristic(self, state):
        # Example heuristic: number of misplaced tiles (can use Manhattan distance if available)
        return state.misplaced_tiles(self.board_size)
        # If you have Manhattan distance: return state.manhattan_distance(self.board_size)

    def solve(self):
        """Solve the puzzle using Greedy Best-First Search (GBFS)"""
        start_time = time.time()

        if not self.is_solvable():
            print("Puzzle is not solvable!")
            return False

        if self.initial_state.is_goal(self.board_size):
            print("Puzzle is already solved!")
            return True

        # Priority queue: (heuristic, state)
        frontier = []
        heapq.heappush(frontier, (self.heuristic(self.initial_state), self.initial_state))
        explored = set()

        while frontier:
            # Update max frontier size for statistics
            self.max_frontier_size = max(self.max_frontier_size, len(frontier))

            _, current_state = heapq.heappop(frontier)

            if current_state in explored:
                continue

            explored.add(current_state)
            self.nodes_explored += 1

            if current_state.is_goal(self.board_size):
                self.solution_path = current_state.path
                self.solve_time = time.time() - start_time
                return True

            neighbors = current_state.get_neighbors(self.board_size)

            for neighbor in neighbors:
                if neighbor not in explored:
                    heapq.heappush(frontier, (self.heuristic(neighbor), neighbor))

        # No solution found
        self.solve_time = time.time() - start_time
        return False

# Test function
def test_gbfs():
    from model import Puzzle

    print("=== GBFS Solver Test ===")

    # Create a simple 3x3 puzzle for faster testing
    puzzle = Puzzle(3)
    print("Initial puzzle state:")
    print(puzzle)
    print()

    solver = GBFSSolver(puzzle)

    print("Checking if puzzle is solvable...")
    if solver.is_solvable():
        print("Puzzle is solvable! Solving with GBFS...")
        success = solver.solve()
        solver.print_solution()
    else:
        print("Puzzle is not solvable!")

if __name__ == "__main__":
    test_gbfs()