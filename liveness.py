"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness, InstructionLiveness
from ir import uses, defs


def solve_liveness(cfg):
    instructions = cfg.function.instructions
    blocks = cfg.blocks

    if not blocks:
        return Liveness({}, {})

    # USE(B) e DEF(B) de cada bloco, de cima para baixo
    use_block = dict()
    def_block = dict()

    for blk_id, block in blocks.items():
        u = set()
        d = set()

        for i in range(block.start, block.stop):
            inst = instructions[i]
            # leituras ocorrem antes da escrita na mesma instrução
            u |= uses(inst) - d
            d |= defs(inst)

        # ordem importante caso 'int x = x;'
        use_block[blk_id] = u
        def_block[blk_id] = d

    # LIVEIN e LIVEOUT começam vazios
    live_in = {blk_id: set() for blk_id in blocks}
    live_out = {blk_id: set() for blk_id in blocks}

    changed = True
    while changed:
        changed = False

        # livein dos sucessores -> liveout do atual.
        for blk_id, block in blocks.items():
            new_out = set()
            for succ in block.successors:
                new_out |= live_in[succ]

            # livein do atual <- use do atual + (liveout do atual - def do atual)
            new_in = use_block[blk_id] | (new_out - def_block[blk_id])

            # atualizar livein e liveout
            if new_out != live_out[blk_id] or new_in != live_in[blk_id]:
                live_out[blk_id] = new_out
                live_in[blk_id] = new_in
                changed = True

    return Liveness(live_in, live_out)


def solve_instruction_liveness(cfg, liveness):
    """Retorne os conjuntos antes e depois de cada instrução."""
    instructions = cfg.function.instructions
    blocks = cfg.blocks

    before = dict()
    after = dict()

    # percorrendo cada bloco de trás para frente a partir de LIVEOUT(B)
    for blk_id, block in blocks.items():
        curr_after = set(liveness.live_out[blk_id])

        # [stop, start)
        for i in range(block.stop - 1, block.start - 1, -1):
            inst = instructions[i]

            # use(i) + (after(i) - def(i))
            after[i] = set(curr_after)
            curr_before = uses(inst) | (curr_after - defs(inst))
            before[i] = set(curr_before)

            curr_after = curr_before

    return InstructionLiveness(before, after)