import subprocess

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
        if u == v:
            continue
        adj.add((u - 1, v - 1))
        if not isDirected:
            adj.add((v - 1, u - 1))

    return adj

def var(pos, vertex, n):
    """Converts (path position, vertex index) to variable ID"""
    return pos * n + vertex + 1

def encode(variables, clauses):
    clauses.append(list(variables)) # At least one
    
    k = len(variables)
    for i in range(k):
        for j in range(i + 1, k):
            clauses.append([-variables[i], -variables[j]]) # At most one

def build_CNF(verticesNum, adj):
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

    return clauses

def call_solver(cnf, vars_num, output_name, solver_name, verbosity):
    with open(output_name, "w") as file:
        file.write(f"p cnf {vars_num} {len(cnf)}\n")
        for clause in cnf:
            file.write(" ".join(str(lit) for lit in clause) + " 0\n")

    return subprocess.run([solver_name, '-model', '-verb=' + str(verbosity) , output_name], stdout=subprocess.PIPE)

if __name__ == "__main__":
    verticesNum, rawEdges = load_graph("")
    adj = build_adjacency(verticesNum, rawEdges, False)
    clauses = build_CNF(verticesNum, adj)

    output_file = "formula.cnf"
    result = call_solver(clauses, verticesNum * verticesNum, output_file, "glucose", 1)
    print(result.stdout)
