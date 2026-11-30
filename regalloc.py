"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness

def allocate(graph, registers=REGISTERS, *, trace=None):
    if not graph:
        return {}

    reg_pool = list(registers)
    k = len(reg_pool)

    # cópia de trabalho para o simplify, preservando as adjacências originais em 'graph'
    active = set(graph.keys())
    adj = {u: set(neighbors) for u, neighbors in graph.items()}
    stack = []

    # ----------
    # |SIMPLIFY|
    # ----------
    # remove nós de grau residual < K. se não houver, escolhe candidato a spill
    while active:
        degrees = {u: len(adj[u] & active) for u in active}
        low_degree_nodes = [u for u in active if degrees[u] < k]

        if low_degree_nodes:
            # desempate determinístico pelo menor ID do LR
            node = min(low_degree_nodes, key=lambda v: v.id)
            is_potential_spill = False
        else:
            # heurística de maior grau residual para candidato potencial a spill
            node = max(active, key=lambda v: (degrees[v], -v.id))
            is_potential_spill = True

        active.remove(node)
        stack.append(node)

        if trace is not None:
            trace.append((node, is_potential_spill))

    # --------
    # |SELECT|
    # --------
    # reinsere na ordem inversa e atribui uma cor livre entre os vizinhos já coloridos
    allocation = {}

    while stack:
        node = stack.pop()

        # vizinhos marcados para spill (None) não ocupam registrador físico
        used_colors = {
            allocation[n]
            for n in graph[node]
            if n in allocation and allocation[n] is not None
        }

        chosen_reg = None
        for reg in reg_pool:
            if reg not in used_colors:
                chosen_reg = reg
                break

        # recebe registrador livre se houver (mesmo se foi candidato potencial); senão None (spill)
        allocation[node] = chosen_reg

    return allocation