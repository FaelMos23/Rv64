"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""

from ir import VReg, defs


def build_live_ranges(cfg, points):
    instructions = cfg.function.instructions
    blocks = cfg.blocks

    if not blocks:
        return {}

    func_symbol = cfg.function.function

    # estrutura (i, phase, v):
    # - vivos antes e depois de cada instrução
    # - ponto "after" para cada definição (inclusive definições mortas)
    all_points = []
    seen = set()

    def add_point(i, phase, v):
        pt = (i, phase, v)
        if pt not in seen:
            seen.add(pt)
            all_points.append(pt)

    for block in blocks.values():
        for i in range(block.start, block.stop):
            inst_defs = defs(instructions[i])

            for v in sorted(points.before[i], key=lambda r: r.id):
                add_point(i, "before", v)

            for v in sorted(points.after[i] | inst_defs, key=lambda r: r.id):
                add_point(i, "after", v)


    # estrutura Union-Find para agrupar componentes conexos não dirigidos
    parent = {pt: pt for pt in all_points}

    # recursiva forma indo aos pais dos pontos
    def find(pt):
        while parent[pt] != pt:
            parent[pt] = parent[parent[pt]]
            pt = parent[pt]
        return pt

    def union(pt1, pt2):
        r1, r2 = find(pt1), find(pt2)
        if r1 != r2:
            parent[r2] = r1


    # conectar pontos dentro de cada instrução e entre instruções consecutivas no bloco
    for block in blocks.values():
        for i in range(block.start, block.stop):
            inst_defs = defs(instructions[i])
            
            # antes <-> depois na mesma instrução (se vivo nos dois lados e não redefinido)
            through = (points.before[i] & points.after[i]) - inst_defs
            for v in through:
                union((i, "before", v), (i, "after", v))
                
            # saída de i <-> entrada de i + 1 dentro do mesmo bloco
            if i + 1 < block.stop:
                for v in points.after[i] & points.before[i + 1]:
                    union((i, "after", v), (i + 1, "before", v))


        # conectar saída do bloco à entrada de cada bloco sucessor no CFG
        last_i = block.stop - 1
        for succ_id in block.successors:
            first_i = blocks[succ_id].start

            # vendo os Vs da última instrução do bloco e da primeira instrução do sucessor
            for v in points.after[last_i] & points.before[first_i]:
                union((last_i, "after", v), (first_i, "before", v))


    # atribuir um novo VReg, com FunctionSymbol e ID
    root_to_lr = {}
    point_to_lr = {}
    next_id = 0

    for pt in all_points:
        root = find(pt)

        # encontrada a raiz, se ainda não houver VReg para essa raiz, criar uma nova
        if root not in root_to_lr:
            root_to_lr[root] = VReg(func_symbol, next_id)
            next_id += 1

        point_to_lr[pt] = root_to_lr[root]


    return point_to_lr