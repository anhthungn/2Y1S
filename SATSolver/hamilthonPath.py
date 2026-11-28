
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
        if isDirected:
            adj.add((v - 1, u - 1))

    return adj

def var(pos, vertex, n):
    """Converts (path position, vertex index) to variable ID"""
    return pos * n + vertex + 1

def build_CNF(verticesNum, adj):
    clauses = []

    # Na kazde pozici cesty lezi prave jeden vrchol
    for pos in range(verticesNum):
        pos_vars = [] # na kazde pozizci je alespon jeden vrchol
        for v in range(verticesNum):
            var_id = var(pos, v, verticesNum)
            pos_vars.append(var_id)

        clauses.append(list(pos_vars))
        for i in range(len(pos_vars)):
            for j in range(i + 1, len(pos_vars)):
                clauses.append([-pos_vars[i], -pos_vars[j]]) # na kazde pozici je nejvyse jeden vrchol

    # Cesta navstivi kazdy vrchol grafu a zadny nezopakuje
    for v in range(verticesNum):
        vertex_vars = []
        for pos in range(verticesNum):
            var_id = var(pos, v, verticesNum)
            vertex_vars.append(var_id)

        clauses.append(list(vertex_vars))
        for i in range(len(vertex_vars)):
            for j in range(i + 1, len(vertex_vars)):
                clauses.append([-vertex_vars[i], -vertex_vars[j]])

    return clauses

def to_dimacs(verticesNum, clauses):
    var_count = verticesNum * verticesNum
    lines = [f"p cnf {var_count} {len(clauses)}"]
    for clause in clauses:
        lines.append(" ".join(map(str, clause)) + " 0")
    return "\n".join(lines)


if __name__ == "__main__":
    verticesNum, rawEdges = load_graph("/Users/dari/Desktop/mff/3. semestr/Logic/2Y1S/SATSolver/Instances/input3.in")
    print("1. Počet vrchoů:", verticesNum, "hrany:", rawEdges)

    adj = build_adjacency(verticesNum, rawEdges, False)
    print("2. Orientované dvojice hran:", sorted(adj))

    clauses = build_CNF(verticesNum, adj)
    print("3. Počet proměnných:", verticesNum * verticesNum)
    print("4. Počet klauzulí:", len(clauses))

    print("\n--- DIMACS CNF ---")
    print(to_dimacs(verticesNum, clauses))
