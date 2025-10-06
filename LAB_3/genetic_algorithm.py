import random
from typing import List, Tuple


class GeneticAlgorithmSolver:
    """
    Advanced Genetic Algorithm implementation for solving quadratic equations
    with customizable parameters including binary encoding, selection methods,
    and crossover strategies. Now with elitism.
    """

    def __init__(
        self,
        a: float,
        b: float,
        c: float,
        integer_length: int = 4,
        fraction_length: int = 6,
        population_size: int = 315,
        mutation_rate: float = 0.46,
        generations: int = 909,
        elitism_count: int = 1,  # Number of elites to preserve
    ):
        """
        Initialize the Genetic Algorithm solver.
        """
        self.a = a
        self.b = b
        self.c = c
        self.integer_length = integer_length
        self.fraction_length = fraction_length
        self.chromosome_length = integer_length + fraction_length + 1  # +1 for sign bit
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.generations = generations
        self.elitism_count = elitism_count

        # Range for x values based on bit representation
        self.max_value = (
            (2**integer_length) - 1 + (2**fraction_length - 1) / (2**fraction_length)
        )
        self.min_value = -self.max_value

    def binary_to_decimal(self, binary_str: str) -> float:
        """Convert binary string to decimal value."""
        if len(binary_str) != self.chromosome_length:
            raise ValueError(
                f"Binary string must be {self.chromosome_length} bits long"
            )

        # Extract sign bit
        sign = -1 if binary_str[0] == "1" else 1

        # Extract integer part
        integer_part = binary_str[1 : self.integer_length + 1]
        integer_value = int(integer_part, 2)

        # Extract fraction part
        fraction_part = binary_str[self.integer_length + 1 :]
        fraction_value = 0
        for i, bit in enumerate(fraction_part):
            if bit == "1":
                fraction_value += 2 ** (-i - 1)

        return sign * (integer_value + fraction_value)

    def decimal_to_binary(self, value: float) -> str:
        """Convert decimal value to binary string."""
        # Determine sign
        sign_bit = "1" if value < 0 else "0"
        value = abs(value)

        # Clamp value to representable range
        value = min(value, self.max_value)

        # Extract integer part
        integer_part = int(value)
        integer_binary = format(integer_part, f"0{self.integer_length}b")

        # Extract fraction part
        fraction_part = value - integer_part
        fraction_binary = ""
        for _ in range(self.fraction_length):
            fraction_part *= 2
            if fraction_part >= 1:
                fraction_binary += "1"
                fraction_part -= 1
            else:
                fraction_binary += "0"

        return sign_bit + integer_binary + fraction_binary

    def fitness_function(self, x: float) -> float:
        """Calculate fitness for a given x value."""
        error = abs(self.a * x**2 + self.b * x + self.c)
        # Higher fitness for lower error
        return 1 / (error + 1e-10)

    def initialize_population(self) -> List[str]:
        """Create initial random population."""
        population = []
        for _ in range(self.population_size):
            # Generate random binary string
            chromosome = "".join(
                random.choice(["0", "1"]) for _ in range(self.chromosome_length)
            )
            population.append(chromosome)
        return population

    def elite_selection(
        self, population: List[str], fitness_scores: List[float]
    ) -> List[str]:
        """
        Elite Selection (Rank-based selection). 
        Selects a small pool of the best individuals and uses them as the 
        base for all parents.
        """
        # Pair chromosome with its fitness score
        scored_population = list(zip(population, fitness_scores))
        
        # Sort by fitness in descending order
        scored_population.sort(key=lambda x: x[1], reverse=True)
        
        # Use the top 10% of the population (or at least 2) as the parent pool
        num_base_parents = max(2, int(len(population) * 0.1)) 
        
        top_parents = [chromo for chromo, fitness in scored_population[:num_base_parents]]
        
        # Randomly choose from the top parents until the population size is reached for mating.
        selected = random.choices(top_parents, k=len(population))

        return selected

    def one_point_crossover(self, parent1: str, parent2: str) -> Tuple[str, str]:
        """One-point crossover."""
        # Select a single random crossover point between index 1 and len-1 (inclusive of 1, exclusive of len)
        crossover_point = random.randint(1, len(parent1) - 1)

        child1 = parent1[:crossover_point] + parent2[crossover_point:]
        child2 = parent2[:crossover_point] + parent1[crossover_point:]

        return child1, child2

    def mutate(self, chromosome: str) -> str:
        """Apply mutation to chromosome."""
        mutated = list(chromosome)
        for i in range(len(mutated)):
            if random.random() < self.mutation_rate:
                mutated[i] = "1" if mutated[i] == "0" else "0"
        return "".join(mutated)

    def solve(self) -> Tuple[List[float], List[float], List[float]]:
        """
        Solve the quadratic equation using genetic algorithm with elitism.
        """
        print(f"Solving equation: {self.a}x² {self.b}x {self.c} = 0")
        print(
            f"Parameters: Population={self.population_size}, Generations={self.generations}"
        )
        print(
            f"Mutation Rate={self.mutation_rate}, Integer Length={self.integer_length}, Fraction Length={self.fraction_length}"
        )
        print(f"Selection: Elite Selection (Rank-based)") # <--- UPDATED PRINT
        print(f"Crossover: One-point")
        print(f"Elitism: Top {self.elitism_count} individual(s) preserved each generation")
        print("-" * 80)

        # Initialize population
        population = self.initialize_population()
        best_fitness_history = []
        average_fitness_history = []

        for generation in range(self.generations):
            # Convert to decimal and calculate fitness
            decimal_population = [
                self.binary_to_decimal(chromo) for chromo in population
            ]
            fitness_scores = [self.fitness_function(x) for x in decimal_population]

            # Track statistics
            best_fitness = max(fitness_scores)
            avg_fitness = sum(fitness_scores) / len(fitness_scores)
            best_fitness_history.append(best_fitness)
            average_fitness_history.append(avg_fitness)

            # Print progress every 100 generations
            if generation % 100 == 0:
                best_idx = fitness_scores.index(best_fitness)
                best_x = decimal_population[best_idx]
                error = abs(self.a * best_x**2 + self.b * best_x + self.c)
                print(
                    f"Generation {generation}: Best x = {best_x:.6f}, Error = {error:.8f}, Fitness = {best_fitness:.6f}"
                )

            # --- ELITISM: Preserve the best chromosome(s) ---
            elite_indices = sorted(
                range(len(fitness_scores)),
                key=lambda i: fitness_scores[i],
                reverse=True,
            )[:self.elitism_count]
            elites = [population[i] for i in elite_indices]

            # Selection using Elite Selection (Rank-based)
            selected_population = self.elite_selection( # <--- UPDATED CALL
                population, fitness_scores
            )

            # Create new population through crossover and mutation
            new_population = []

            for i in range(0, len(selected_population) - 1, 2):
                parent1 = selected_population[i]
                parent2 = selected_population[i + 1]

                # One-point crossover
                child1, child2 = self.one_point_crossover(parent1, parent2)

                # Mutation
                child1 = self.mutate(child1)
                child2 = self.mutate(child2)

                new_population.extend([child1, child2])

            # Remove excess individuals to make space for elites
            if len(new_population) > self.population_size - self.elitism_count:
                new_population = new_population[: self.population_size - self.elitism_count]

            # Add elites
            new_population.extend(elites)

            # If still short, add random individuals
            while len(new_population) < self.population_size:
                chromosome = "".join(
                    random.choice(["0", "1"]) for _ in range(self.chromosome_length)
                )
                new_population.append(chromosome)

            population = new_population

        # Final evaluation
        final_decimal_population = [
            self.binary_to_decimal(chromo) for chromo in population
        ]
        final_fitness_scores = [
            self.fitness_function(x) for x in final_decimal_population
        ]

        # Find best solutions
        sorted_indices = sorted(
            range(len(final_fitness_scores)),
            key=lambda i: final_fitness_scores[i],
            reverse=True,
        )

        # Get top unique solutions
        solutions = []
        tolerance = 1e-3

        for idx in sorted_indices:
            x_val = final_decimal_population[idx]
            is_unique = True

            for existing_sol in solutions:
                if abs(x_val - existing_sol) < tolerance:
                    is_unique = False
                    break

            if is_unique:
                solutions.append(x_val)
                if len(solutions) >= 2:  # Quadratic has at most 2 roots
                    break

        return solutions, best_fitness_history, average_fitness_history


def main():
    """Main function to run the genetic algorithm."""
    # Equation: x² - 3x -18 = 0
    # This equation has roots at x = 6 and x = -3
    a, b, c = 1, -3, -18

    # Create solver with specified parameters
    solver = GeneticAlgorithmSolver(
        a=a,
        b=b,
        c=c,
        integer_length=4,
        fraction_length=6,
        population_size=315,
        mutation_rate=0.46,
        generations=909,
        elitism_count=1,  # Number of elites to preserve
    )

    # Solve the equation
    solutions, best_fitness_history, avg_fitness_history = solver.solve()

    print("\n" + "=" * 80)
    print("FINAL RESULTS")
    print("=" * 80)
    print(f"Equation: {a}x²  {b}x  {c} = 0")
    print(f"Theoretical solutions: x = -3 and x = 6")
    print("\nGenetic Algorithm Results:")

    for i, sol in enumerate(solutions):
        error = abs(a * sol**2 + b * sol + c)
        print(f"Root {i+1}: x = {sol:.6f}, Error = {error:.8f}")

    # Calculate final statistics
    print(f"\nAlgorithm Statistics:")
    print(f"Best fitness achieved: {max(best_fitness_history):.6f}")
    print(f"Final average fitness: {avg_fitness_history[-1]:.6f}")
    print(
        f"Convergence: {'Good' if max(best_fitness_history) > 1000 else 'Moderate' if max(best_fitness_history) > 100 else 'Poor'}"
    )


if __name__ == "__main__":
    main()