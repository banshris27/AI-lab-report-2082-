import time
import heapq
from solver_base import SolverBase, PuzzleState

class UCSSolver(SolverBase):
    """Uniform Cost Search solver for 15-puzzle"""

    def solve(self):
        """Solve the puzzle using Uniform Cost Search (UCS)"""
        start_time = time.time()

        if not self.is_solvable():
            print("Puzzle is not solvable!")
            return False

        if self.initial_state.is_goal(self.board_size):
            print("Puzzle is already solved!")
            return True

        # Priority queue: (cost, state)
        frontier = []
        heapq.heappush(frontier, (0, self.initial_state))
        explored = {}

        while frontier:
            # Update max frontier size for statistics
            self.max_frontier_size = max(self.max_frontier_size, len(frontier))

            cost, current_state = heapq.heappop(frontier)

            # If already explored with lower cost, skip
            if current_state in explored and explored[current_state] <= cost:
                continue

            explored[current_state] = cost
            self.nodes_explored += 1

            if current_state.is_goal(self.board_size):
                self.solution_path = current_state.path
                self.solve_time = time.time() - start_time
                return True

            neighbors = current_state.get_neighbors(self.board_size)
            for neighbor in neighbors:
                neighbor_cost = cost + 1  # Each move has cost 1
                if neighbor not in explored or neighbor_cost < explored.get(neighbor, float('inf')):
                    heapq.heappush(frontier, (neighbor_cost, neighbor))

        self.solve_time = time.time() - start_time
        return False

# Test function
def test_ucs():
    from model import Puzzle

    print("=== UCS Solver Test ===")

    # Create a simple 3x3 puzzle for faster testing
    puzzle = Puzzle(3)
    print("Initial puzzle state:")
    print(puzzle)
    print()

    solver = UCSSolver(puzzle)

    print("Checking if puzzle is solvable...")
    if solver.is_solvable():
        print("Puzzle is solvable! Solving with UCS...")
        success = solver.solve()
        solver.print_solution()
    else:
        print("Puzzle is not solvable!")

if __name__ == "__main__":
    test_ucs()