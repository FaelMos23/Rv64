"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
from ir import Move, defs


def build_interference(cfg, points, ranges):
    instructions = cfg.function.instructions
    blocks = cfg.blocks

    if not blocks or not ranges:
        return {}

    # inicializando vértices vazios, mesmo para definições mortas
    graph = {lr: set() for lr in ranges.values()}

    def add_edge(u, v):
        if u != v:
            graph[u].add(v)
            graph[v].add(u)

    # clique na entrada da função (apenas na primeira instrução de entry)
    if cfg.entry is not None:
        entry_idx = blocks[cfg.entry].start
        entry_lrs = list({ranges[(entry_idx, "before", v)] for v in points.before[entry_idx]})

        # conexão entre todos os LRs vivos na entrada da função
        # Ex.: {v0, v1, v2, v3}
        #   ->  [v0-v1, v0-v2, v0-v3, v1-v2, v1-v3, v2-v3]
        for idx_a in range(len(entry_lrs)):
            for idx_b in range(idx_a + 1, len(entry_lrs)):
                add_edge(entry_lrs[idx_a], entry_lrs[idx_b])


    # conexão entre cada definição (inclusive mortas) e os LRs vivos após a instrução
    for block in blocks.values():
        for i in range(block.start, block.stop):
            inst = instructions[i]
            inst_defs = defs(inst)
            if not inst_defs:
                continue

            # exceção para Move (d, s): não cria aresta entre d (after) e s (before)
            src_lr = None
            if isinstance(inst, Move):
                src_lr = ranges[(i, "before", inst.src)]

            # para cada definição d, criar arestas com todos os LRs vivos após a instrução (exceto s se for Move)
            for d in inst_defs:
                def_lr = ranges[(i, "after", d)]

                for v in points.after[i]:
                    live_lr = ranges[(i, "after", v)]

                    if isinstance(inst, Move) and live_lr == src_lr:
                        continue

                    add_edge(def_lr, live_lr)


    return graph