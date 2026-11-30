"""Seleção de instruções baseada em padrões de árvores e programação dinâmica."""

from patterns import Choice, SelectionTable, Need, Args, Pattern, children


class Selector:
    """Selecione coberturas sem executar expressões ou emitir instruções."""

    def __init__(self, rules):
        self.rules = tuple(rules)

    def analyze(self, expr):
        """Calcule mínimos por nó/classe sem emitir instruções."""
        table = SelectionTable()

        def compute(node):
            if node is None:
                return

            for child in children(node):
                compute(child)

            for rule in self.rules:
                subproblems = []
                if not self._match_and_collect(rule.pattern, node, subproblems):
                    continue

                total_cost = rule.cost
                possible = True

                for sub_node, sub_class in subproblems:
                    sub_choice = table.lookup(sub_node, sub_class)
                    if sub_choice is None:
                        possible = False
                        break
                    total_cost += sub_choice.cost

                if possible:
                    existing = table.lookup(node, rule.result)
                    if existing is None or total_cost < existing.cost:
                        table.put(node, rule.result, Choice(total_cost, rule, tuple(subproblems)))

        compute(expr)
        return table

    def _match_and_collect(self, pattern, node, subproblems) -> bool:
        if isinstance(pattern, Need):
            subproblems.append((node, pattern.result))
            return True

        if isinstance(pattern, Pattern):
            if pattern.kind is not None and not isinstance(node, pattern.kind):
                return False

            if pattern.operator is not None and getattr(node, "operator", None) != pattern.operator:
                return False

            if pattern.predicate is not None:
                res = pattern.predicate(node)
                if res is None or res is False:
                    return False

            node_children = children(node)

            if len(pattern.children) == 1 and isinstance(pattern.children[0], Args):
                arg_class = pattern.children[0].result
                for arg_node in node_children:
                    subproblems.append((arg_node, arg_class))
                return True

            if pattern.children:
                if len(pattern.children) != len(node_children):
                    return False
                for child_pat, child_node in zip(pattern.children, node_children):
                    if not self._match_and_collect(child_pat, child_node, subproblems):
                        return False

            return True

        return False