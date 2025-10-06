import itertools
from typing import List, Tuple
from tabulate import tabulate

class PropositionalClause:
    """Represents a logical clause in propositional logic (disjunction of literals)"""
    
    def __init__(self, literals: List[str]):
        self.literals = set(literals)
    
    def __str__(self):
        if not self.literals:
            return "EMPTY"  # Empty clause (contradiction)
        return " OR ".join(sorted(self.literals))
    
    def __eq__(self, other):
        return self.literals == other.literals
    
    def __hash__(self):
        return hash(frozenset(self.literals))
    
    def is_empty(self):
        return len(self.literals) == 0
    
    def resolve_with(self, other):
        """Apply resolution between this clause and another clause.
        Returns (resolvent, resolved_literal)"""
        for lit1 in self.literals:
            for lit2 in other.literals:
                if lit1.startswith('NOT_') and lit2 == lit1[4:]:
                    new_literals = (self.literals - {lit1}) | (other.literals - {lit2})
                    return PropositionalClause(list(new_literals)), lit2
                elif lit2.startswith('NOT_') and lit1 == lit2[4:]:
                    new_literals = (self.literals - {lit1}) | (other.literals - {lit2})
                    return PropositionalClause(list(new_literals)), lit1
        return None, None

def propositional_resolution(clauses: List[PropositionalClause]) -> Tuple[bool, List[Tuple[str,str,str,str]]]:
    """Execute resolution algorithm on propositional clauses and return steps as table rows"""
    clauses_set = set(clauses)
    steps_table = []  # Each row: (Clause 1, Clause 2, Resolvent, Rule Applied)
    
    iteration = 1
    while True:
        iteration_new = set()
        clause_list = list(clauses_set)
        
        for i in range(len(clause_list)):
            for j in range(i + 1, len(clause_list)):
                resolvent, resolved_literal = clause_list[i].resolve_with(clause_list[j])
                if resolvent is not None:
                    rule = f"Resolved on {resolved_literal}"
                    steps_table.append((str(clause_list[i]), str(clause_list[j]), str(resolvent), rule))
                    if resolvent.is_empty():
                        return True, steps_table
                    iteration_new.add(resolvent)
        
        if iteration_new.issubset(clauses_set):
            return False, steps_table
        
        clauses_set.update(iteration_new)
        iteration += 1

# === Engine & Oil Light Scenario ===
print("=== Engine & Oil Light Propositional Logic ===\n")

# Display Question with Notation
premises_table = [
    ["Premise 1", "The engine starts iff the key is turned.", "E ↔ K"],
    ["Premise 2", "If the engine starts, the oil light turns off.", "E → ¬O"],
    ["Premise 3", "The key is turned.", "K"],
    ["Premise 4", "The oil light is on or the temperature gauge is broken.", "O ∨ T"],
    ["Premise 5", "The oil light turns off.", "¬O"],
    ["Conclusion", "The temperature gauge is broken.", "T"]
]

print("=== Question (Premises & Conclusion) ===")
print(tabulate(premises_table, headers=["Type", "Statement", "Logic Representation"], tablefmt="grid"))

# Clauses in CNF (for resolution)
clauses = [
    PropositionalClause(['NOT_E', 'K']),    # Premise 1 part 1: E ↔ K => (¬E ∨ K)
    PropositionalClause(['NOT_K', 'E']),    # Premise 1 part 2: E ↔ K => (¬K ∨ E)
    PropositionalClause(['NOT_E', 'NOT_O']),# Premise 2: E → ¬O => (¬E ∨ ¬O)
    PropositionalClause(['K']),             # Premise 3: K
    PropositionalClause(['O', 'T']),        # Premise 4: O ∨ T
    PropositionalClause(['NOT_O']),         # Premise 5: ¬O
    PropositionalClause(['NOT_T'])          # Negation of conclusion: ¬T
]

# Apply resolution
result, table_steps = propositional_resolution(clauses)

# Display Solution Steps in Table
print("\n=== Resolution Steps ===")
print(tabulate(table_steps, headers=["Clause 1", "Clause 2", "Resolvent", "Rule Applied"], tablefmt="grid"))

# Display Final Conclusion
print(f"\nConclusion: {'Query is PROVABLE (Temperature gauge is broken)' if result else 'Query is NOT provable'}")
