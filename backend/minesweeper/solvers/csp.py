"""High-performance Minesweeper CSP + Connected-Component Backtracking + Exact Probability Solver."""

from __future__ import annotations

from collections import defaultdict, deque
import math
import time
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

from ..game import Coord, GameStatus, MinesweeperGame
from .base import AnalysisResult, BaseSolver, SolverMove, StrategyTag


class CSPSolver(BaseSolver):
    """Multi-stage Constraint Satisfaction & Exact Combinatorial Probability Solver.

    Pipeline:
      1. Single-cell deterministic constraint propagation (O(N) fixed point).
      2. Pairwise generalized subset / difference elimination (solves 1-2-1, 1-2-2-1, etc.).
      3. Connected-component decomposition + MRV/degree-ordered forward-checking backtracking.
      4. Global combinatorial coupling with remaining total mines and interior cells
         to obtain exact marginal mine probabilities P(mine | board).
      5. Lowest-risk move selection with information-gain tie-breaking.
    """

    key = "csp"
    name = "CSP Probability AI (v2)"
    description = (
        "Constraint propagation + subset elimination + connected-component exact "
        "backtracking with global combinatorial mine probability inference."
    )

    def __init__(
        self,
        max_exact_component_vars: int = 24,
        max_backtrack_nodes: int = 60_000,
    ) -> None:
        self.max_exact_component_vars = max_exact_component_vars
        self.max_backtrack_nodes = max_backtrack_nodes

    def analyze(self, game: MinesweeperGame, compute_heatmap: bool = True) -> AnalysisResult:
        t0 = time.perf_counter()

        if game.is_over():
            return AnalysisResult(
                recommended_move=SolverMove(
                    action="leave",
                    reason="Game is already over.",
                    strategy="no_moves",
                    confidence=1.0,
                ),
                elapsed_ms=(time.perf_counter() - t0) * 1000.0,
            )

        if game.status == GameStatus.READY or not game.revealed:
            r, c = game.rows // 2, game.cols // 2
            return AnalysisResult(
                recommended_move=SolverMove(
                    action="reveal",
                    row=r,
                    col=c,
                    reason=f"Opening move at center ({r}, {c}) to maximize zero-region expansion.",
                    strategy="opening",
                    confidence=1.0,
                    mine_probability=0.0,
                ),
                safe_cells=[(r, c)],
                probabilities={(r, c): 0.0} if compute_heatmap else {},
                elapsed_ms=(time.perf_counter() - t0) * 1000.0,
            )

        all_hidden: Set[Coord] = {
            (r, c)
            for r in range(game.rows)
            for c in range(game.cols)
            if (r, c) not in game.revealed and (r, c) not in game.flagged
        }
        if not all_hidden:
            return AnalysisResult(
                recommended_move=SolverMove(
                    action="leave",
                    reason="No unrevealed cells remain.",
                    strategy="no_moves",
                    confidence=1.0,
                ),
                elapsed_ms=(time.perf_counter() - t0) * 1000.0,
            )

        # Build initial constraints from revealed numbered tiles
        raw_constraints: List[Tuple[Set[Coord], int]] = []
        conflict_detected = False
        for r, c in game.revealed:
            val = game.visible_value(r, c)
            if val is None or val <= 0:
                continue
            nbrs = game.neighbors(r, c)
            unknowns = {n for n in nbrs if n in all_hidden}
            flagged_cnt = sum(1 for n in nbrs if n in game.flagged)
            rem = val - flagged_cnt
            if rem < 0 or rem > len(unknowns):
                conflict_detected = True
                continue
            if unknowns:
                raw_constraints.append((unknowns, rem))

        # Stage 1 & 2: Iterative single-cell + pairwise subset deduction
        known_safe: Set[Coord] = set()
        known_mines: Set[Coord] = set()
        deduction_source: Dict[Coord, StrategyTag] = {}

        changed = True
        while changed:
            changed = False

            # Simplify constraints using known_safe / known_mines
            simplified: Dict[FrozenSet[Coord], int] = {}
            for cells, rem in raw_constraints:
                rem_adj = rem - sum(1 for cell in cells if cell in known_mines)
                active = frozenset(
                    cell for cell in cells if cell not in known_safe and cell not in known_mines
                )
                if rem_adj < 0 or rem_adj > len(active):
                    conflict_detected = True
                    continue
                if not active:
                    continue
                if active in simplified and simplified[active] != rem_adj:
                    conflict_detected = True
                    continue
                simplified[active] = rem_adj

            # Stage 1: Direct single-cell rules
            for active, rem in simplified.items():
                if rem == 0:
                    for cell in active:
                        if cell not in known_safe:
                            known_safe.add(cell)
                            deduction_source.setdefault(cell, "basic_deduction")
                            changed = True
                elif rem == len(active):
                    for cell in active:
                        if cell not in known_mines:
                            known_mines.add(cell)
                            deduction_source.setdefault(cell, "basic_deduction")
                            changed = True

            if changed:
                continue

            # Stage 2: Pairwise generalized subset / difference elimination
            constraint_list = list(simplified.items())
            cell_to_indices: Dict[Coord, List[int]] = defaultdict(list)
            for idx, (active, _) in enumerate(constraint_list):
                for cell in active:
                    cell_to_indices[cell].append(idx)

            seen_pairs: Set[Tuple[int, int]] = set()
            for indices in cell_to_indices.values():
                n_idx = len(indices)
                for i in range(n_idx):
                    idx_a = indices[i]
                    for j in range(i + 1, n_idx):
                        idx_b = indices[j]
                        pair = (idx_a, idx_b) if idx_a < idx_b else (idx_b, idx_a)
                        if pair in seen_pairs:
                            continue
                        seen_pairs.add(pair)

                        set_a, rem_a = constraint_list[idx_a]
                        set_b, rem_b = constraint_list[idx_b]
                        diff_ab = set_a - set_b
                        diff_ba = set_b - set_a
                        delta = rem_a - rem_b

                        # mines(diff_ab) - mines(diff_ba) == delta
                        if delta == len(diff_ab):
                            for cell in diff_ab:
                                if cell not in known_mines:
                                    known_mines.add(cell)
                                    deduction_source.setdefault(cell, "subset_deduction")
                                    changed = True
                            for cell in diff_ba:
                                if cell not in known_safe:
                                    known_safe.add(cell)
                                    deduction_source.setdefault(cell, "subset_deduction")
                                    changed = True
                        elif -delta == len(diff_ba):
                            for cell in diff_ba:
                                if cell not in known_mines:
                                    known_mines.add(cell)
                                    deduction_source.setdefault(cell, "subset_deduction")
                                    changed = True
                            for cell in diff_ab:
                                if cell not in known_safe:
                                    known_safe.add(cell)
                                    deduction_source.setdefault(cell, "subset_deduction")
                                    changed = True

        # Rebuild active reduced constraints after deterministic propagation
        active_constraints: List[Tuple[FrozenSet[Coord], int]] = []
        seen_sets: Dict[FrozenSet[Coord], int] = {}
        for cells, rem in raw_constraints:
            rem_adj = rem - sum(1 for cell in cells if cell in known_mines)
            active = frozenset(
                cell for cell in cells if cell not in known_safe and cell not in known_mines
            )
            if rem_adj < 0 or rem_adj > len(active):
                conflict_detected = True
                continue
            if not active:
                continue
            if active in seen_sets and seen_sets[active] != rem_adj:
                conflict_detected = True
                continue
            seen_sets[active] = rem_adj
        active_constraints = list(seen_sets.items())

        frontier_cells: Set[Coord] = set()
        for active, _ in active_constraints:
            frontier_cells.update(active)

        remaining_hidden = all_hidden - known_safe - known_mines
        interior_cells = remaining_hidden - frontier_cells
        mines_left = game.total_mines - len(game.flagged) - len(known_mines)

        # Quick global mine-count check before backtracking
        if mines_left == 0 and remaining_hidden:
            for cell in remaining_hidden:
                known_safe.add(cell)
                deduction_source.setdefault(cell, "global_mine_count")
            remaining_hidden = set()
            frontier_cells = set()
            interior_cells = set()
            active_constraints = []
        elif mines_left == len(remaining_hidden) and remaining_hidden:
            for cell in remaining_hidden:
                known_mines.add(cell)
                deduction_source.setdefault(cell, "global_mine_count")
            remaining_hidden = set()
            frontier_cells = set()
            interior_cells = set()
            active_constraints = []

        # Decide whether we need Stage 3 (exact backtracking & probability inference)
        need_probabilities = compute_heatmap or (not known_safe and not known_mines)
        probabilities: Dict[Coord, float] = {}
        component_count = 0
        exact_components = 0

        for cell in known_safe:
            probabilities[cell] = 0.0
        for cell in known_mines:
            probabilities[cell] = 1.0

        if need_probabilities and (frontier_cells or interior_cells):
            components = self._split_components(active_constraints)
            component_count = len(components)

            exact_results: List[Tuple[List[Coord], Dict[int, int], List[Dict[int, int]]]] = []
            approx_components: List[Tuple[List[Coord], List[Tuple[FrozenSet[Coord], int]]]] = []

            for comp_vars, comp_cons in components:
                if len(comp_vars) <= self.max_exact_component_vars:
                    ordered_vars = self._order_variables(comp_vars, comp_cons)
                    res = self._solve_component_exact(ordered_vars, comp_cons, mines_left)
                    if res is not None:
                        ways_by_m, cell_ways_by_m = res
                        if ways_by_m:
                            exact_results.append((ordered_vars, ways_by_m, cell_ways_by_m))
                            exact_components += 1
                            continue
                        else:
                            conflict_detected = True
                approx_components.append((comp_vars, comp_cons))

            # Estimate probabilities for any oversized/approximated components first
            approx_expected_mines = 0.0
            for comp_vars, comp_cons in approx_components:
                est = self._estimate_component_probabilities(comp_vars, comp_cons)
                for cell, p in est.items():
                    probabilities[cell] = p
                    approx_expected_mines += p

            # Combine exact components with global mine-count combinatorics
            effective_mines_left = max(0, round(mines_left - approx_expected_mines))
            exact_probs, interior_prob, exact_conflict = self._combine_exact_components(
                exact_results=exact_results,
                num_interior=len(interior_cells),
                mines_left=effective_mines_left,
            )
            if exact_conflict:
                conflict_detected = True

            for cell, prob in exact_probs.items():
                probabilities[cell] = prob
                if not approx_components and not conflict_detected:
                    if prob <= 1e-12:
                        known_safe.add(cell)
                        deduction_source.setdefault(cell, "backtracking_deduction")
                    elif prob >= 1.0 - 1e-12:
                        known_mines.add(cell)
                        deduction_source.setdefault(cell, "backtracking_deduction")

            if interior_cells:
                if interior_prob is None:
                    rem_count = len(interior_cells)
                    fallback_p = (
                        min(1.0, max(0.0, effective_mines_left / rem_count))
                        if rem_count > 0
                        else 0.0
                    )
                    interior_prob = fallback_p
                for cell in interior_cells:
                    probabilities[cell] = interior_prob
                if not approx_components and not conflict_detected:
                    if interior_prob <= 1e-12:
                        for cell in interior_cells:
                            known_safe.add(cell)
                            deduction_source.setdefault(cell, "global_mine_count")
                    elif interior_prob >= 1.0 - 1e-12:
                        for cell in interior_cells:
                            known_mines.add(cell)
                            deduction_source.setdefault(cell, "global_mine_count")

        safe_list = sorted(known_safe)
        mine_list = sorted(known_mines - known_safe)
        move = self._choose_move(
            game=game,
            safe_list=safe_list,
            mine_list=mine_list,
            deduction_source=deduction_source,
            probabilities=probabilities,
            frontier_cells=frontier_cells,
            all_hidden=all_hidden,
            conflict_detected=conflict_detected,
        )

        return AnalysisResult(
            recommended_move=move,
            safe_cells=safe_list,
            mine_cells=mine_list,
            probabilities=probabilities if compute_heatmap else {},
            frontier_size=len(frontier_cells),
            component_count=component_count,
            exact_components=exact_components,
            elapsed_ms=(time.perf_counter() - t0) * 1000.0,
            conflict_detected=conflict_detected,
        )

    def _split_components(
        self, constraints: List[Tuple[FrozenSet[Coord], int]]
    ) -> List[Tuple[List[Coord], List[Tuple[FrozenSet[Coord], int]]]]:
        """Partition frontier variables and constraints into independent connected components."""
        cell_to_cons: Dict[Coord, List[int]] = defaultdict(list)
        for idx, (cells, _) in enumerate(constraints):
            for cell in cells:
                cell_to_cons[cell].append(idx)

        visited_cons: Set[int] = set()
        components: List[Tuple[List[Coord], List[Tuple[FrozenSet[Coord], int]]]] = []

        for start_idx in range(len(constraints)):
            if start_idx in visited_cons:
                continue
            comp_cons_idx: List[int] = []
            comp_vars_set: Set[Coord] = set()
            q: deque[int] = deque([start_idx])
            visited_cons.add(start_idx)

            while q:
                c_idx = q.popleft()
                comp_cons_idx.append(c_idx)
                cells, _ = constraints[c_idx]
                for cell in cells:
                    if cell not in comp_vars_set:
                        comp_vars_set.add(cell)
                        for next_c in cell_to_cons[cell]:
                            if next_c not in visited_cons:
                                visited_cons.add(next_c)
                                q.append(next_c)

            comp_vars = sorted(comp_vars_set)
            comp_cons = [constraints[i] for i in comp_cons_idx]
            components.append((comp_vars, comp_cons))

        components.sort(key=lambda item: len(item[0]))
        return components

    def _order_variables(
        self,
        comp_vars: List[Coord],
        comp_cons: List[Tuple[FrozenSet[Coord], int]],
    ) -> List[Coord]:
        """Order variables to keep frontier cut width small for early forward-checking pruning."""
        var_to_cons: Dict[Coord, Set[int]] = defaultdict(set)
        for idx, (cells, _) in enumerate(comp_cons):
            for cell in cells:
                var_to_cons[cell].add(idx)

        remaining = set(comp_vars)
        ordered: List[Coord] = []
        active_cons: Set[int] = set()

        while remaining:
            if not active_cons:
                best = max(remaining, key=lambda v: (len(var_to_cons[v]), -v[0], -v[1]))
            else:
                best = max(
                    remaining,
                    key=lambda v: (
                        len(var_to_cons[v] & active_cons),
                        len(var_to_cons[v]),
                        -v[0],
                        -v[1],
                    ),
                )
            ordered.append(best)
            remaining.remove(best)
            active_cons.update(var_to_cons[best])

        return ordered

    def _solve_component_exact(
        self,
        ordered_vars: List[Coord],
        comp_cons: List[Tuple[FrozenSet[Coord], int]],
        max_mines_allowed: int,
    ) -> Optional[Tuple[Dict[int, int], List[Dict[int, int]]]]:
        """Backtrack with incremental forward checking; returns None if node budget exceeded."""
        n_vars = len(ordered_vars)
        n_cons = len(comp_cons)
        var_to_idx = {v: i for i, v in enumerate(ordered_vars)}

        var_cons: List[List[int]] = [[] for _ in range(n_vars)]
        con_rem_mines: List[int] = []
        con_unassigned: List[int] = []

        for c_idx, (cells, target) in enumerate(comp_cons):
            con_rem_mines.append(target)
            con_unassigned.append(len(cells))
            for cell in cells:
                var_cons[var_to_idx[cell]].append(c_idx)

        assignment = [0] * n_vars
        ways_by_mines: Dict[int, int] = defaultdict(int)
        cell_ways_by_mines: List[Dict[int, int]] = [defaultdict(int) for _ in range(n_vars)]
        nodes = 0
        aborted = False

        def backtrack(depth: int, mines_used: int) -> None:
            nonlocal nodes, aborted
            if aborted:
                return
            nodes += 1
            if nodes > self.max_backtrack_nodes:
                aborted = True
                return

            if mines_used > max_mines_allowed:
                return

            if depth == n_vars:
                ways_by_mines[mines_used] += 1
                for i in range(n_vars):
                    if assignment[i]:
                        cell_ways_by_mines[i][mines_used] += 1
                return

            related = var_cons[depth]
            # Try both 0 (safe) and 1 (mine)
            for val in (0, 1):
                if mines_used + val > max_mines_allowed:
                    continue
                feasible = True
                for c_idx in related:
                    new_rem = con_rem_mines[c_idx] - val
                    new_unassigned = con_unassigned[c_idx] - 1
                    if new_rem < 0 or new_rem > new_unassigned:
                        feasible = False
                        break

                if not feasible:
                    continue

                assignment[depth] = val
                for c_idx in related:
                    con_rem_mines[c_idx] -= val
                    con_unassigned[c_idx] -= 1

                backtrack(depth + 1, mines_used + val)

                for c_idx in related:
                    con_rem_mines[c_idx] += val
                    con_unassigned[c_idx] += 1

                if aborted:
                    return

        backtrack(0, 0)
        if aborted:
            return None
        return dict(ways_by_mines), [dict(d) for d in cell_ways_by_mines]

    def _combine_exact_components(
        self,
        exact_results: List[Tuple[List[Coord], Dict[int, int], List[Dict[int, int]]]],
        num_interior: int,
        mines_left: int,
    ) -> Tuple[Dict[Coord, float], Optional[float], bool]:
        """Combine independent exact component mine-count distributions with interior combinatorics."""
        k = len(exact_results)
        if k == 0:
            if num_interior == 0:
                return {}, None, False
            p_int = min(1.0, max(0.0, mines_left / num_interior))
            return {}, p_int, False

        # Prefix DP: prefix[i][m] = ways for components 0..i-1 to use m mines
        prefix: List[Dict[int, int]] = [{0: 1}]
        for _, ways_by_m, _ in exact_results:
            prev = prefix[-1]
            nxt: Dict[int, int] = defaultdict(int)
            for m_prev, w_prev in prev.items():
                for m_cur, w_cur in ways_by_m.items():
                    total_m = m_prev + m_cur
                    if total_m <= mines_left:
                        nxt[total_m] += w_prev * w_cur
            prefix.append(dict(nxt))

        # Suffix DP: suffix[i][m] = ways for components i..k-1 to use m mines
        suffix: List[Dict[int, int]] = [{} for _ in range(k + 1)]
        suffix[k] = {0: 1}
        for i in range(k - 1, -1, -1):
            _, ways_by_m, _ = exact_results[i]
            nxt = suffix[i + 1]
            cur: Dict[int, int] = defaultdict(int)
            for m_cur, w_cur in ways_by_m.items():
                for m_nxt, w_nxt in nxt.items():
                    total_m = m_cur + m_nxt
                    if total_m <= mines_left:
                        cur[total_m] += w_cur * w_nxt
            suffix[i] = dict(cur)

        # Total valid global configurations weighting interior cells by comb(num_interior, mines_left - m_total)
        total_global_ways = 0
        interior_mine_weighted = 0
        for m_total, w_frontier in prefix[k].items():
            rem_for_interior = mines_left - m_total
            if 0 <= rem_for_interior <= num_interior:
                comb_val = math.comb(num_interior, rem_for_interior)
                weight = w_frontier * comb_val
                total_global_ways += weight
                if num_interior > 0 and rem_for_interior > 0:
                    interior_mine_weighted += w_frontier * math.comb(
                        num_interior - 1, rem_for_interior - 1
                    )

        # If global mine count cannot be matched (e.g. user misplaced a flag), fall back to unweighted per-component marginals
        if total_global_ways == 0:
            fallback_probs: Dict[Coord, float] = {}
            for ordered_vars, ways_by_m, cell_ways_by_m in exact_results:
                comp_total = sum(ways_by_m.values())
                if comp_total == 0:
                    continue
                for idx, cell in enumerate(ordered_vars):
                    mine_ways = sum(cell_ways_by_m[idx].values())
                    fallback_probs[cell] = mine_ways / comp_total
            return fallback_probs, None, True

        probs: Dict[Coord, float] = {}
        for i, (ordered_vars, _, cell_ways_by_m) in enumerate(exact_results):
            # Combine prefix[i] and suffix[i+1] into ways_other[m_other]
            ways_other: Dict[int, int] = defaultdict(int)
            for m_l, w_l in prefix[i].items():
                for m_r, w_r in suffix[i + 1].items():
                    m_o = m_l + m_r
                    if m_o <= mines_left:
                        ways_other[m_o] += w_l * w_r

            # Precompute global multiplier for each mine count m_i of component i
            multiplier_for_mi: Dict[int, int] = {}
            possible_mi = set()
            for d in cell_ways_by_m:
                possible_mi.update(d.keys())

            for m_i in possible_mi:
                mult = 0
                for m_o, w_o in ways_other.items():
                    rem_int = mines_left - m_i - m_o
                    if 0 <= rem_int <= num_interior:
                        mult += w_o * math.comb(num_interior, rem_int)
                multiplier_for_mi[m_i] = mult

            for idx, cell in enumerate(ordered_vars):
                mine_global_ways = 0
                for m_i, c_ways in cell_ways_by_m[idx].items():
                    mine_global_ways += c_ways * multiplier_for_mi.get(m_i, 0)
                probs[cell] = mine_global_ways / total_global_ways

        interior_prob: Optional[float] = None
        if num_interior > 0:
            interior_prob = interior_mine_weighted / total_global_ways

        return probs, interior_prob, False

    def _estimate_component_probabilities(
        self,
        comp_vars: List[Coord],
        comp_cons: List[Tuple[FrozenSet[Coord], int]],
    ) -> Dict[Coord, float]:
        """Fast local constraint-relaxation fallback for oversized frontier components."""
        probs: Dict[Coord, float] = {v: 0.2 for v in comp_vars}
        for _ in range(12):
            accum: Dict[Coord, List[float]] = defaultdict(list)
            for cells, target in comp_cons:
                s = sum(probs[c] for c in cells)
                if s <= 1e-9:
                    ratio = target / len(cells)
                    for c in cells:
                        accum[c].append(min(1.0, max(0.0, ratio)))
                else:
                    scale = target / s
                    for c in cells:
                        accum[c].append(min(1.0, max(0.0, probs[c] * scale)))
            for v in comp_vars:
                if accum[v]:
                    probs[v] = sum(accum[v]) / len(accum[v])
        return probs

    def _choose_move(
        self,
        game: MinesweeperGame,
        safe_list: List[Coord],
        mine_list: List[Coord],
        deduction_source: Dict[Coord, StrategyTag],
        probabilities: Dict[Coord, float],
        frontier_cells: Set[Coord],
        all_hidden: Set[Coord],
        conflict_detected: bool,
    ) -> SolverMove:
        # Prefer revealing a 100% safe cell first (advances board info immediately)
        if safe_list:
            # Prefer safe cells that touch more unknown neighbors (higher information gain)
            best_safe = max(
                safe_list,
                key=lambda cell: (
                    sum(1 for n in game.neighbors(*cell) if n in all_hidden),
                    -cell[0],
                    -cell[1],
                ),
            )
            src = deduction_source.get(best_safe, "basic_deduction")
            reason_map = {
                "basic_deduction": f"Constraint propagation: ({best_safe[0]}, {best_safe[1]}) is 100% safe (all adjacent mines accounted for).",
                "subset_deduction": f"Subset elimination: coupled neighbor constraints prove ({best_safe[0]}, {best_safe[1]}) is 100% safe.",
                "backtracking_deduction": f"Exact backtracking: ({best_safe[0]}, {best_safe[1]}) is safe across all valid frontier solutions.",
                "global_mine_count": f"Global mine-count deduction: remaining mines force ({best_safe[0]}, {best_safe[1]}) to be 100% safe.",
            }
            return SolverMove(
                action="reveal",
                row=best_safe[0],
                col=best_safe[1],
                reason=reason_map.get(src, f"Deduced ({best_safe[0]}, {best_safe[1]}) is safe."),
                strategy=src,
                confidence=1.0,
                mine_probability=0.0,
            )

        # If no safe cells yet, flag a 100% certain mine
        if mine_list:
            target = mine_list[0]
            src = deduction_source.get(target, "basic_deduction")
            return SolverMove(
                action="flag",
                row=target[0],
                col=target[1],
                reason=f"Certain mine deduced via {src.replace('_', ' ')}: flagging ({target[0]}, {target[1]}).",
                strategy=src,
                confidence=1.0,
                mine_probability=1.0,
            )

        # Otherwise, pick the lowest-probability hidden cell
        candidates = sorted(all_hidden)
        if not probabilities:
            target = candidates[0]
            return SolverMove(
                action="reveal",
                row=target[0],
                col=target[1],
                reason=f"Conflict fallback: board flags appear inconsistent; revealing ({target[0]}, {target[1]}).",
                strategy="conflict_fallback",
                confidence=0.5,
                mine_probability=0.5,
            )

        min_prob = min(probabilities.get(c, 1.0) for c in candidates)
        eps = 1e-4
        near_best = [c for c in candidates if probabilities.get(c, 1.0) <= min_prob + eps]

        def tie_score(cell: Coord) -> Tuple[int, int, int, int]:
            # Slight preference for frontier cells (more local info), and corners/edges if interior
            in_frontier = 1 if cell in frontier_cells else 0
            revealed_nbrs = sum(1 for n in game.neighbors(*cell) if n in game.revealed)
            is_corner = 1 if cell[0] in (0, game.rows - 1) and cell[1] in (0, game.cols - 1) else 0
            return (in_frontier, revealed_nbrs, is_corner, -cell[0] - cell[1])

        chosen = max(near_best, key=tie_score)
        p_mine = probabilities.get(chosen, min_prob)
        p_safe = max(0.0, min(1.0, 1.0 - p_mine))

        if conflict_detected:
            reason = (
                f"Flag inconsistency detected — best estimated safe move is ({chosen[0]}, {chosen[1]}) "
                f"with {p_mine * 100:.1f}% estimated mine risk."
            )
            strategy: StrategyTag = "conflict_fallback"
        else:
            reason = (
                f"No guaranteed safe cell — exact probability inference picks ({chosen[0]}, {chosen[1]}) "
                f"with lowest mine risk ({p_mine * 100:.1f}%)."
            )
            strategy = "probability_guess"

        return SolverMove(
            action="reveal",
            row=chosen[0],
            col=chosen[1],
            reason=reason,
            strategy=strategy,
            confidence=p_safe,
            mine_probability=p_mine,
        )
