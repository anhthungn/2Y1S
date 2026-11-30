import subprocess
from argparse import ArgumentParser

def load_graph(filepath):
    """Load a graph from a file in DIMACS edge format"""
    
    verticesNum = None
    edgesNum = None
    edges = []

    with open(filepath, "r") as f:
        for raw_line in f:
            line = raw_line.strip()
            
            if not line or line.startswith("c"):
                continue
            
            parts = line.split()
            if parts[0] == "p" and len(parts) == 4 and parts[1] == "edge":
                verticesNum = int(parts[2])
                edgesNum = int(parts[3])
            elif parts[0] == "e" and len(parts) == 3:
                edges.append((int(parts[1]), int(parts[2])))

    return verticesNum, edges

def build_adjacency(verticesNum, edges, isDirected):
    """Creates a set of directed edges between vertices"""
    
    if verticesNum < 1:
        raise ValueError("Graph must have at least one vertex")

    adj = set()
    for u, v in edges:
        if u == v:  # Ignore self-loops
            continue
        # Converts 1-based indexing to 0-based indexing
        adj.add((u - 1, v - 1))
        if not isDirected:
            adj.add((v - 1, u - 1))

    return adj

def var(pos, vertex, n):
    """Converts (path position, vertex index) to variable ID"""
    return pos * n + vertex + 1

def encode(variables, clauses):
    """Appends CNF clauses to ensure exactly one variable in variables is true"""
    clauses.append(list(variables)) # At least one
    
    k = len(variables)
    for i in range(k):
        for j in range(i + 1, k):
            clauses.append([-variables[i], -variables[j]]) # At most one

def build_CNF(verticesNum, adj):
    """Builds a CNF formula for the Hamiltonian path problem"""
    clauses = []

    # Exactly one vertex can occupy each pos in the path
    for pos in range(verticesNum):
        pos_vars = []
        for v in range(verticesNum):
            var_id = var(pos, v, verticesNum)
            pos_vars.append(var_id)
        encode(pos_vars, clauses)

    # Each vertex is visited at exactly one pos in the path
    for v in range(verticesNum):
        vertex_vars = []
        for pos in range(verticesNum):
            var_id = var(pos, v, verticesNum)
            vertex_vars.append(var_id)
        encode(vertex_vars, clauses)

    # Adjacent vertices in the path must be connected by an edge
    for pos in range(verticesNum - 1):
        for u in range(verticesNum):
            for v in range(verticesNum):
                if (u, v) not in adj:
                    clauses.append([-var(pos, u, verticesNum), -var(pos + 1, v, verticesNum)])

    return clauses

def call_solver(cnf, vars_num, output_name, solver_name, verbosity):
    """Write the CNF formula in DIMACS format and run the external SAT solver"""
    with open(output_name, "w") as file:
        file.write(f"p cnf {vars_num} {len(cnf)}\n")
        for clause in cnf:
            file.write(' '.join(str(lit) for lit in clause) + ' 0\n')

    return subprocess.run([solver_name, '-model', '-verb=' + str(verbosity) , output_name], stdout=subprocess.PIPE)

def parse_solution(result, verticesNum):
    """Decode the model into a Hamiltonian path (None if UNSAT)"""
    output = result.stdout.decode("utf-8")

    if result.returncode == 20 or "s UNSATISFIABLE" in output:
        return

    # Get values from lines starting with 'v'
    model = []
    for line in output.splitlines():
        if line.startswith("v"):
            parts = line.split()
            model.extend(int(v) for v in parts[1:])

    if 0 in model:
        model.remove(0)

    # Reconstruct the path
    path = []
    for pos in range(verticesNum):
        for v in range(verticesNum):
            if model[var(pos, v, verticesNum) - 1] > 0:
                path.append(v + 1) # Convert back to 1-based indexing
                break

    return path

def print_result(result, verticesNum):
    """Print the solver output and the Hamiltonian path"""
    for line in result.stdout.decode("utf-8").splitlines():
        print(line)

    path = parse_solution(result, verticesNum)

    if path is None:
        print("Hamiltonian path does not exist.")
    else:
        print("Hamiltonian path:", " -> ".join(map(str, path)))

if __name__ == "__main__":

    parser = ArgumentParser()

    parser.add_argument(
        "-i",
        "--input",
        default="Instances/input3.in",
        type=str,
        help=(
            "The instance file"
        )
    )

    parser.add_argument(
        "-o",
        "--output",
        default="formula.cnf",
        type=str,
        help=(
            "Output file for the DIMACS format (i.e. the CNF formula)"
        )
    )

    parser.add_argument(
        "-s",
        "--solver",
        default="./glucose",
        type=str,
        help=(
            "The SAT solver to be used"
        )
    )

    parser.add_argument(
        "-v",
        "--verb",
        default=1,
        type=int,
        choices=range(0, 2),
        help=(
            "Verbosity of the SAT solver used"
        )
    )

    parser.add_argument(
        "-d",
        "--directed",
        action="store_true",
        help=(
            "Assume the input graph is directed"
        )
    )

    args = parser.parse_args()

    # Load input graph and build adjancency set
    verticesNum, rawEdges = load_graph(args.input)
    adj = build_adjacency(verticesNum, rawEdges, args.directed)

    # Build the Hamiltonian path CNF formula
    cnf = build_CNF(verticesNum, adj)
    vars_num = verticesNum * verticesNum

    # Solve the CNF formula and print the result
    result = call_solver(cnf, vars_num, args.output, args.solver, args.verb)
    print_result(result, verticesNum)

