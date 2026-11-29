"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness

from ir import (
    LabelInstr,
    Beq,
    Bne,
    Blt,
    Bge,
    Beqz,
    Bnez,
    Jump,
    Return,
)

# diferente de Jump, Branch não possui um nome apenas, mas sim cada possibilidade de Branch
BRANCHES = (Beq, Bne, Blt, Bge, Beqz, Bnez)


def build_cfg(function):
    instructions = function.instructions
    n = len(instructions)

    # função sem instruções tem CFG vazio e entrada None
    if n == 0:
        return CFG(function, {}, None)

    # criar blocos na primeira instrução, a cada label e após cada branch/jump/return
    # stop do bloco é a instrução seguinte à última [start, stop)
    # estamos usando o start dos blocos como ID, já que cada bloco começa em uma instrução diferente
    starts = {0}
    label_to_idx = {}

    for i, inst in enumerate(instructions):
        if isinstance(inst, LabelInstr):
            starts.add(i)
            label_to_idx[inst.label] = i

        elif isinstance(inst, (*BRANCHES, Jump, Return)):
            # só inicia novo bloco se houver instrução seguinte (evita bloco extra no fim)
            if i + 1 < n:
                starts.add(i + 1)

    sorted_starts = sorted(starts)
    blocks: dict[int, BasicBlock] = {}

    # construir blocos e definir sucessores conforme a última instrução de cada bloco
    for idx, start in enumerate(sorted_starts):
        # fim desse bloco é o início do próximo bloco, seguindo [start, stop)
        stop = sorted_starts[idx + 1] if idx + 1 < len(sorted_starts) else n    # caso especial do último bloco
        last_inst = instructions[stop - 1]
        successors = set()

        if isinstance(last_inst, BRANCHES):
            # then
            successors.add(label_to_idx[last_inst.target])
            if stop < n:
                # else
                successors.add(stop)

        elif isinstance(last_inst, Jump):
            successors.add(label_to_idx[last_inst.target])

        elif isinstance(last_inst, Return):
            pass  # nenhum sucessor

        else:
            if stop < n:
                successors.add(stop)

        blocks[start] = BasicBlock(start, stop, set(), successors)

    # preencher predecessores baseado nos sucessores
    for start, block in blocks.items():
        for succ in block.successors:
            blocks[succ].predecessors.add(start)

    return CFG(function, blocks, 0)