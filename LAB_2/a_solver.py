import heapq
import time
from solver_base import SolverBase, PuzzleState

class ASolver(SolverBase):
    """A* Search solver for 15-puzzle"""

    def heuristic(self, state):
        # Example heuristic: number of misplaced tiles (can use Manhattan distance if available)
        # For better performance, use Manhattan distance if implemented in PuzzleState
        return state.misplaced_tiles(self.board_size)
        # If you have Manhattan distance: return state.manhattan_distance(self.board_size)

    def solve(self):
        """Solve the puzzle using A* Search"""
        start_time = time.time()

        if not self.is_solvable():
            print("Puzzle is not solvable!")
            return False

        if self.initial_state.is_goal(self.board_size):
            print("Puzzle is already solved!")
            return True

        # Priority queue: (cost + heuristic, cost, state)
        frontier = []
        heapq.heappush(frontier, (self.heuristic(self.initial_state), 0, self.initial_state))
        explored = {}

        while frontier:
            # Update max frontier size for statistics
            self.max_frontier_size = max(self.max_frontier_size, len(frontier))

            f, cost, current_state = heapq.heappop(frontier)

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
                    heapq.heappush(
                        frontier,
                        (neighbor_cost + self.heuristic(neighbor), neighbor_cost, neighbor)
                    )

        self.solve_time = time.time() - start_time
        return False

# Test function
def test_a_star():
    from model import Puzzle

    print("=== A* Solver Test ===")

    # Create a simple 3x3 puzzle for faster testing
    puzzle = Puzzle(3)
    print("Initial puzzle state:")
    print(puzzle)
    print()

    solver = ASolver(puzzle)

    print("Checking if puzzle is solvable...")
    if solver.is_solvable():
        print("Puzzle is solvable! Solving with A*...")
        success = solver.solve()
        solver.print_solution()
    else:
        print("Puzzle is not solvable!")

if __name__ == "__main__":
    test_a_star()