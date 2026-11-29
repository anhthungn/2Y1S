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

## Encoding

The problem is encoded using $n^2$ propositional variables $x_{p,v}$ for $p \in \{0, \dots, n-1\}$ and $v \in \{0, \dots, n-1\}$, representing that vertex $v$ is visited at position $p$ in the path (using 0-based internal indexing). Each pair $(p, v)$ is mapped to a unique DIMACS variable ID in $\{1, \dots, n^2\}$ via:

$$\text{var}(p, v) = p \cdot n + v + 1$$