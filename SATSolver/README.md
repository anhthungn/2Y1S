# Documentation

## Problem description

Given a graph $G = (V, E)$ with $n = \vert{}V\vert{}$ vertices, the **Hamiltonian path problem** asks whether there exists a simple path $(v_0, v_1, \dots, v_{n-1})$ that visits every vertex in $V$ exactly once. Depending on the selected command-line mode, $G$ is treated either as an undirected graph (default) or as a directed graph (`-d` / `--directed`). Unlike the Hamiltonian cycle problem, the last vertex $v_{n-1}$ does not need to be connected back to the starting vertex $v_0$.

Input graphs are provided in the **DIMACS edge format**. An example of a valid input file is:

```text
c Malá splnitelná instance (5 vrcholů, 6 hran)
c Jedna z Hamiltonovských cest: 1 -> 2 -> 3 -> 4 -> 5
p edge 5 6
e 1 2
e 2 3
e 3 4
e 4 5
e 2 4
e 1 5
```

where:
- Lines starting with `c` are comments and are ignored.
- The header line `p edge <verticesNum> <edgesNum>` specifies the number of vertices $n$ and edges $m$.
- Each `e <u> <v>` line defines an edge between vertices $u$ and $v$ using 1-based indexing ($1 \le u, v \le n$). Self-loops ($u = v$) are ignored, and in undirected mode each edge `e <u> <v>` allows traversal in both directions.

## Encoding

The problem is encoded using $n^2$ propositional variables $x_{p,v}$ for $p \in \{0, \dots, n-1\}$ and $v \in \{0, \dots, n-1\}$, representing that vertex $v$ is visited at position $p$ in the path (using 0-based internal indexing). Each pair $(p, v)$ is mapped to a unique DIMACS variable ID in $\{1, \dots, n^2\}$ via:

$$\text{var}(p, v) = p \cdot n + v + 1$$

Let $E' \subseteq V \times V$ denote the set of allowed directed transitions between distinct vertices (for undirected graphs, $(u, v) \in E'$ and $(v, u) \in E'$ whenever $\{u, v\} \in E$ and $u \neq v$). To represent the decision problem of whether a Hamiltonian path exists in $G$, we use the following constraints:

- **Each position in the path is occupied by at least one vertex**

  $$\bigwedge_{p=0}^{n-1} \bigvee_{v=0}^{n-1} x_{p,v}$$

- **No two vertices occupy the same position at the same time (at-most-one)**

  $$\bigwedge_{p=0}^{n-1} \bigwedge_{0 \le u < v < n} (\neg x_{p,u} \vee \neg x_{p,v})$$

- **Each vertex is visited at least once**

  $$\bigwedge_{v=0}^{n-1} \bigvee_{p=0}^{n-1} x_{p,v}$$

- **No vertex is visited at two different positions (at-most-one)**

  $$\bigwedge_{v=0}^{n-1} \bigwedge_{0 \le p_1 < p_2 < n} (\neg x_{p_1,v} \vee \neg x_{p_2,v})$$

- **Consecutive vertices in the path must be connected by an edge**

  $$\bigwedge_{p=0}^{n-2} \bigwedge_{(u, v) \notin E'} (\neg x_{p,u} \vee \neg x_{p+1,v})$$

## User documentation

Basic usage:

```bash
python3 HamiltonianPath.py [-h] [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}] [-d]
```

Command-line options:

- `-h`, `--help` : Show a help message and exit.
- `-i INPUT`, `--input INPUT` : The instance file. Default: `"Instances/input3.in"`.
- `-o OUTPUT`, `--output OUTPUT` : Output file for the DIMACS format (i.e. the CNF formula). Default: `"formula.cnf"`.
- `-s SOLVER`, `--solver SOLVER` : The SAT solver to be used. Default: `"./glucose"`.
- `-v {0,1}`, `--verb {0,1}` : Verbosity of the SAT solver used. Default: `1`.
- `-d`, `--directed` : Assume the input graph is directed.

Example commands:

```bash
# Solve the default instance as an undirected graph
python3 HamiltonianPath.py

# Solve a specific instance without solver statistics
python3 HamiltonianPath.py -i Instances/input1.in -v 0

# Solve an instance as a directed graph
python3 HamiltonianPath.py -i Instances/input3.in -d
```

## Example instances

Sample graph instances are located in the `Instances/` directory:

- `Instances/input1.in`: A small satisfiable graph instance.
- `Instances/input2.in`: The Petersen graph (10 vertices, 15 edges).
- `Instances/input3.in`: Default satisfiable graph instance.
- `Instances/input4.in`: An unsatisfiable (UNSAT) graph instance — the star graph (4 vertices, 3 edges).
- `Instances/input5.in`: A 3-vertex, 2-edge graph that is satisfiable as an undirected graph and unsatisfiable (UNSAT) when treated as a directed graph (`-d`).