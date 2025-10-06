import re
from typing import Dict, List, Optional, Set, Tuple, Union

class Term:
    """Represents a term in first-order logic"""
    pass

class Variable(Term):
    def __init__(self, name: str):
        self.name = name
    
    def __str__(self):
        return self.name
    
    def __eq__(self, other):
        return isinstance(other, Variable) and self.name == other.name
    
    def __hash__(self):
        return hash(('var', self.name))

class Constant(Term):
    def __init__(self, name: str):
        self.name = name
    
    def __str__(self):
        return self.name
    
    def __eq__(self, other):
        return isinstance(other, Constant) and self.name == other.name
    
    def __hash__(self):
        return hash(('const', self.name))

class Function(Term):
    def __init__(self, name: str, args: List[Term]):
        self.name = name
        self.args = args
    
    def __str__(self):
        if not self.args:
            return self.name
        return f"{self.name}({', '.join(str(arg) for arg in self.args)})"
    
    def __eq__(self, other):
        return (isinstance(other, Function) and 
                self.name == other.name and 
                self.args == other.args)
    
    def __hash__(self):
        return hash(('func', self.name, tuple(self.args)))

class Predicate:
    def __init__(self, name: str, args: List[Term], negated: bool = False):
        self.name = name
        self.args = args
        self.negated = negated
    
    def __str__(self):
        pred_str = f"{self.name}({', '.join(str(arg) for arg in self.args)})"
        return f"NOT_{pred_str}" if self.negated else pred_str
    
    def __eq__(self, other):
        return (isinstance(other, Predicate) and 
                self.name == other.name and 
                self.args == other.args and 
                self.negated == other.negated)
    
    def __hash__(self):
        return hash(('pred', self.name, tuple(self.args), self.negated))
    
    def negate(self):
        return Predicate(self.name, self.args, not self.negated)

class FOLClause:
    """Represents a clause in first-order logic"""
    
    def __init__(self, predicates: List[Predicate]):
        self.predicates = predicates
    
    def __str__(self):
        if not self.predicates:
            return "EMPTY"  # Empty clause
        return " OR ".join(str(pred) for pred in self.predicates)
    
    def __eq__(self, other):
        return isinstance(other, FOLClause) and set(self.predicates) == set(other.predicates)
    
    def __hash__(self):
        return hash(frozenset(self.predicates))
    
    def is_empty(self):
        return len(self.predicates) == 0
    
    def get_variables(self) -> Set[Variable]:
        variables = set()
        for pred in self.predicates:
            for arg in pred.args:
                if isinstance(arg, Variable):
                    variables.add(arg)
        return variables

def substitute(term: Term, substitution: Dict[Variable, Term]) -> Term:
    """Apply substitution to a term"""
    if isinstance(term, Variable):
        return substitution.get(term, term)
    elif isinstance(term, Constant):
        return term
    elif isinstance(term, Function):
        new_args = [substitute(arg, substitution) for arg in term.args]
        return Function(term.name, new_args)
    return term

def substitute_predicate(pred: Predicate, substitution: Dict[Variable, Term]) -> Predicate:
    """Apply substitution to a predicate"""
    new_args = [substitute(arg, substitution) for arg in pred.args]
    return Predicate(pred.name, new_args, pred.negated)

def substitute_clause(clause: FOLClause, substitution: Dict[Variable, Term]) -> FOLClause:
    """Apply substitution to a clause"""
    new_predicates = [substitute_predicate(pred, substitution) for pred in clause.predicates]
    return FOLClause(new_predicates)

def occurs_check(var: Variable, term: Term) -> bool:
    """Check if variable occurs in term (prevents infinite structures)"""
    if isinstance(term, Variable):
        return var == term
    elif isinstance(term, Function):
        return any(occurs_check(var, arg) for arg in term.args)
    return False

def unify_terms(term1: Term, term2: Term, substitution: Optional[Dict[Variable, Term]] = None) -> Optional[Dict[Variable, Term]]:
    """Unify two terms"""
    if substitution is None:
        substitution = {}
    
    # Apply current substitution
    term1 = substitute(term1, substitution)
    term2 = substitute(term2, substitution)
    
    if term1 == term2:
        return substitution
    
    if isinstance(term1, Variable):
        if occurs_check(term1, term2):
            return None
        substitution[term1] = term2
        return substitution
    
    if isinstance(term2, Variable):
        if occurs_check(term2, term1):
            return None
        substitution[term2] = term1
        return substitution
    
    if isinstance(term1, Function) and isinstance(term2, Function):
        if term1.name != term2.name or len(term1.args) != len(term2.args):
            return None
        
        for arg1, arg2 in zip(term1.args, term2.args):
            substitution = unify_terms(arg1, arg2, substitution)
            if substitution is None:
                return None
        return substitution
    
    return None

def unify_predicates(pred1: Predicate, pred2: Predicate) -> Optional[Dict[Variable, Term]]:
    """Unify two predicates if they are complementary"""
    if pred1.name != pred2.name or len(pred1.args) != len(pred2.args):
        return None
    
    if pred1.negated == pred2.negated:
        return None  # Not complementary
    
    substitution = {}
    for arg1, arg2 in zip(pred1.args, pred2.args):
        substitution = unify_terms(arg1, arg2, substitution)
        if substitution is None:
            return None
    
    return substitution

def rename_variables(clause: FOLClause, suffix: str) -> FOLClause:
    """Rename variables in clause to avoid conflicts"""
    var_mapping = {}
    
    def rename_term(term: Term) -> Term:
        if isinstance(term, Variable):
            if term not in var_mapping:
                var_mapping[term] = Variable(term.name + suffix)
            return var_mapping[term]
        elif isinstance(term, Function):
            new_args = [rename_term(arg) for arg in term.args]
            return Function(term.name, new_args)
        return term
    
    new_predicates = []
    for pred in clause.predicates:
        new_args = [rename_term(arg) for arg in pred.args]
        new_predicates.append(Predicate(pred.name, new_args, pred.negated))
    
    return FOLClause(new_predicates)

def resolve_clauses(clause1: FOLClause, clause2: FOLClause) -> List[FOLClause]:
    """Resolve two clauses using unification"""
    # Rename variables to avoid conflicts
    clause1_renamed = rename_variables(clause1, "1")
    clause2_renamed = rename_variables(clause2, "2")
    
    resolvents = []
    
    for i, pred1 in enumerate(clause1_renamed.predicates):
        for j, pred2 in enumerate(clause2_renamed.predicates):
            substitution = unify_predicates(pred1, pred2)
            if substitution is not None:
                # Create resolvent by removing unified predicates
                new_predicates = []
                
                # Add remaining predicates from clause1
                for k, pred in enumerate(clause1_renamed.predicates):
                    if k != i:
                        new_predicates.append(substitute_predicate(pred, substitution))
                
                # Add remaining predicates from clause2
                for k, pred in enumerate(clause2_renamed.predicates):
                    if k != j:
                        new_predicates.append(substitute_predicate(pred, substitution))
                
                resolvent = FOLClause(new_predicates)
                resolvents.append(resolvent)
    
    return resolvents

def fol_resolution(clauses: List[FOLClause]) -> Tuple[bool, List[str]]:
    """Execute resolution algorithm on first-order logic clauses"""
    clauses_set = set(clauses)
    steps = []
    
    steps.append("Starting clauses:")
    for i, clause in enumerate(clauses):
        steps.append(f"  {i+1}. {clause}")
    
    iteration = 1
    while True:
        steps.append(f"\nIteration {iteration}:")
        new_clauses = set()
        
        clause_list = list(clauses_set)
        for i in range(len(clause_list)):
            for j in range(i + 1, len(clause_list)):
                resolvents = resolve_clauses(clause_list[i], clause_list[j])
                for resolvent in resolvents:
                    steps.append(f"  Combining '{clause_list[i]}' and '{clause_list[j]}' -> '{resolvent}'")
                    
                    if resolvent.is_empty():
                        steps.append("  SUCCESS: Empty clause derived! Contradiction established.")
                        return True, steps
                    
                    new_clauses.add(resolvent)
        
        if new_clauses.issubset(clauses_set) or not new_clauses:
            steps.append("  No new clauses generated. Resolution terminates.")
            return False, steps
        
        clauses_set.update(new_clauses)
        iteration += 1
        
        if iteration > 10:  # Prevent infinite loops
            steps.append("  Maximum iterations reached.")
            break
    
    return False, steps

print("First-Order Logic framework implemented successfully!")
print("=== Question 2: Pugu, Anmol and Heroes ===")
print()
print("Given facts:")
print("1. Anyone whom Pugu admires possesses star quality")
print("2. Any hero who lacks rehearsal experience cannot perform")
print("3. Anmol possesses hero status")
print("4. Any hero who lacks work commitment cannot rehearse")
print("5. Anyone who cannot perform lacks star quality")
print()
print("Objective: If Anmol lacks work commitment, then Pugu does not admire Anmol")
print()

print("Converting to First-Order Predicate Logic:")
print("Predicates:")
print("  Admires(p_c,x_v) - Pugu admires x_v")
print("  StarQuality(x_v) - x_v possesses star quality")
print("  Hero(x_v) - x_v is a hero")
print("  RehearsalExp(x_v) - x_v has rehearsal experience")
print("  CanPerform(x_v) - x_v can perform")
print("  WorkCommitment(x_v) - x_v has work commitment")
print("Constants: Pugu_c, Anmol_c")
print()

print("FOPL statements:")
print("1. For all x_v (Admires(Pugu_c,x_v) -> StarQuality(x_v))")
print("2. For all x_v (Hero(x_v) AND NOT_RehearsalExp(x_v) -> NOT_CanPerform(x_v))")
print("3. Hero(Anmol_c)")
print("4. For all x_v (Hero(x_v) AND NOT_WorkCommitment(x_v) -> NOT_RehearsalExp(x_v))")
print("5. For all x_v (NOT_CanPerform(x_v) -> NOT_StarQuality(x_v))")
print()

print("Converting to CNF:")
print("1. NOT_Admires(Pugu_c,x_v) OR StarQuality(x_v)")
print("2. NOT_Hero(x_v) OR RehearsalExp(x_v) OR NOT_CanPerform(x_v)")
print("3. Hero(Anmol_c)")
print("4. NOT_Hero(x_v) OR WorkCommitment(x_v) OR NOT_RehearsalExp(x_v)")
print("5. CanPerform(x_v) OR NOT_StarQuality(x_v)")
print()

# Create constants and variables
x_v = Variable('x_v')
pugu_c = Constant('Pugu_c')
anmol_c = Constant('Anmol_c')

# Create clauses
clauses = [
    # 1. NOT_Admires(Pugu_c,x_v) OR StarQuality(x_v)
    FOLClause([Predicate('Admires', [pugu_c, x_v]).negate(), Predicate('StarQuality', [x_v])]),
    
    # 2. NOT_Hero(x_v) OR RehearsalExp(x_v) OR NOT_CanPerform(x_v)
    FOLClause([Predicate('Hero', [x_v]).negate(), Predicate('RehearsalExp', [x_v]), Predicate('CanPerform', [x_v]).negate()]),
    
    # 3. Hero(Anmol_c)
    FOLClause([Predicate('Hero', [anmol_c])]),
    
    # 4. NOT_Hero(x_v) OR WorkCommitment(x_v) OR NOT_RehearsalExp(x_v)
    FOLClause([Predicate('Hero', [x_v]).negate(), Predicate('WorkCommitment', [x_v]), Predicate('RehearsalExp', [x_v]).negate()]),
    
    # 5. CanPerform(x_v) OR NOT_StarQuality(x_v)
    FOLClause([Predicate('CanPerform', [x_v]), Predicate('StarQuality', [x_v]).negate()]),
]

# Add assumption: Anmol lacks work commitment
clauses.append(FOLClause([Predicate('WorkCommitment', [anmol_c]).negate()]))

# Add negation of conclusion: Pugu admires Anmol
clauses.append(FOLClause([Predicate('Admires', [pugu_c, anmol_c])]))

print("Knowledge base with assumption and negated conclusion:")
for i, clause in enumerate(clauses):
    print(f"  {i+1}. {clause}")
print()

# Apply resolution
result, steps = fol_resolution(clauses)

print("Resolution Process:")
for step in steps[:15]:  # Show first 15 steps
    print(step)
if len(steps) > 15:
    print("... (more steps)")
    print(steps[-1])  # Show the final result

print(f"\nConclusion: The statement is {'PROVABLE' if result else 'NOT provable'}")
if result:
    print("Therefore: If Anmol lacks work commitment, then Pugu does not admire Anmol.")