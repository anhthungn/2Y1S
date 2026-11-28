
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
    return pos * n + vertex + 1

def build_CNF(verticesNum, adj):
    clauses = []

    


if __name__ == "__main__":
    verticesNum, rawEdges = load_graph("SATSolver/Instances/input3.in")
    adj = build_adjacency(verticesNum, rawEdges, False)