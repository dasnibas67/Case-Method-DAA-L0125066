from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class ProjectItem:
    code: str
    name: str
    cost: int       # Biaya RAB dalam Juta Rupiah (w_i)
    benefit: int    # Penerima manfaat dalam KK (v_i)

    @property
    def ratio(self) -> float:
        return self.benefit / self.cost


@dataclass
class NodeLog:
    node_id: int
    parent_id: int
    level: int
    decision: str
    weight: int
    value: int
    bound: Optional[float]
    note: str


# 5 proyek pertama dari dataset DU-RKPDes kelompok
PROJECTS_N5: List[ProjectItem] = [
    ProjectItem("P01", "Rabat Beton Jalan Usaha Tani Dusun I", 136, 290),
    ProjectItem("P02", "Pembangunan Drainase Lingkungan RW 02", 92, 188),
    ProjectItem("P03", "Pemasangan PJU Tenaga Surya Jalan Desa", 58, 166),
    ProjectItem("P04", "Pembangunan Talud Penahan Tanah Dusun III", 104, 198),
    ProjectItem("P05", "Rehabilitasi Posyandu Melati & Alat Antropometri", 46, 134),
]


def solve_backtracking(items: Sequence[ProjectItem], capacity: int):
    ordered = sorted(items, key=lambda x: (x.ratio, x.benefit, -x.cost), reverse=True)
    n = len(ordered)

    def fractional_bound(start_idx: int, cur_w: int, cur_v: int) -> float:
        rem = capacity - cur_w
        ub = float(cur_v)
        for k in range(start_idx, n):
            if ordered[k].cost <= rem:
                rem -= ordered[k].cost
                ub += ordered[k].benefit
            else:
                ub += rem * (ordered[k].benefit / ordered[k].cost)
                break
        return ub

    best_v, best_w = 0, 0
    best_x = [0] * n
    cur_x = [0] * n
    logs: List[NodeLog] = []
    counter = 0

    def dfs(level: int, cur_w: int, cur_v: int, decision: str, parent_id: int):
        nonlocal counter, best_v, best_w, best_x
        counter += 1
        nid = counter

        if cur_w > capacity:
            logs.append(NodeLog(nid, parent_id, level, decision, cur_w, cur_v, None, "Pangkas (melebihi pagu)"))
            return

        ub = fractional_bound(level, cur_w, cur_v)
        if ub < best_v or (ub == best_v and level < n and cur_w >= best_w):
            logs.append(NodeLog(nid, parent_id, level, decision, cur_w, cur_v, ub, f"Pangkas (UB <= {best_v})"))
            return

        if level == n:
            if cur_v > best_v or (cur_v == best_v and cur_w < best_w):
                best_v, best_w = cur_v, cur_w
                best_x = cur_x[:]
                logs.append(NodeLog(nid, parent_id, level, decision, cur_w, cur_v, ub, f"Solusi baru Z* = {best_v}"))
            else:
                logs.append(NodeLog(nid, parent_id, level, decision, cur_w, cur_v, ub, "Daun layak"))
            return

        logs.append(NodeLog(nid, parent_id, level, decision, cur_w, cur_v, ub, "Ekspansi"))

        item = ordered[level]
        cur_x[level] = 1
        dfs(level + 1, cur_w + item.cost, cur_v + item.benefit, f"{item.code}=1", nid)

        cur_x[level] = 0
        dfs(level + 1, cur_w, cur_v, f"{item.code}=0", nid)

    dfs(0, 0, 0, "Akar", 0)
    chosen = sorted([ordered[i].code for i in range(n) if best_x[i] == 1])
    return best_v, best_w, chosen, logs


def solve_brute_force(items: Sequence[ProjectItem], capacity: int) -> Tuple[int, int, List[str], int, int]:
    n = len(items)
    best_v, best_w, best_mask = 0, 0, 0
    leaves, nodes = 0, 0

    def rec(idx: int, cw: int, cv: int, mask: int):
        nonlocal best_v, best_w, best_mask, leaves, nodes
        nodes += 1
        if idx == n:
            leaves += 1
            if cw <= capacity and (cv > best_v or (cv == best_v and cw < best_w)):
                best_v, best_w, best_mask = cv, cw, mask
            return
        rec(idx + 1, cw, cv, mask)
        rec(idx + 1, cw + items[idx].cost, cv + items[idx].benefit, mask | (1 << idx))

    rec(0, 0, 0, 0)
    chosen = [items[i].code for i in range(n) if (best_mask >> i) & 1]
    return best_v, best_w, chosen, leaves, nodes


def solve_greedy(items: Sequence[ProjectItem], capacity: int) -> Tuple[int, int, List[str], int]:
    ordered = sorted(items, key=lambda x: (x.ratio, x.benefit, -x.cost), reverse=True)
    cw, cv, steps = 0, 0, 0
    chosen = []
    for it in ordered:
        steps += 1
        if cw + it.cost <= capacity:
            cw += it.cost
            cv += it.benefit
            chosen.append(it.code)
    chosen.sort()
    return cv, cw, chosen, steps


def solve_dp(items: Sequence[ProjectItem], capacity: int) -> Tuple[int, int, List[str], int]:
    n = len(items)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    cells = 0
    for i in range(1, n + 1):
        wi, vi = items[i - 1].cost, items[i - 1].benefit
        for w in range(capacity + 1):
            cells += 1
            dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - wi] + vi) if wi <= w else dp[i - 1][w]

    max_v = dp[n][capacity]
    eff_w = capacity
    while eff_w > 0 and dp[n][eff_w - 1] == max_v:
        eff_w -= 1

    chosen = []
    w_cur = eff_w
    for i in range(n, 0, -1):
        if dp[i][w_cur] != dp[i - 1][w_cur]:
            chosen.append(items[i - 1].code)
            w_cur -= items[i - 1].cost
    chosen.sort()
    return max_v, eff_w - w_cur, chosen, cells


if __name__ == "__main__":
    W = 300
    bt_v, bt_w, bt_items, bt_logs = solve_backtracking(PROJECTS_N5, W)

    print(f"Penelusuran Runut-Balik (n = {len(PROJECTS_N5)}, W = {W} Juta Rp):")
    print("ID | Induk | Aras | Keputusan | Biaya | Manfaat | Batas Atas | Keterangan")
    for lg in bt_logs:
        b_txt = f"{lg.bound:.2f}" if lg.bound is not None else "-"
        print(f"{lg.node_id:2d} | {lg.parent_id:5d} | {lg.level:4d} | {lg.decision:<9} | {lg.weight:5d} | {lg.value:7d} | {b_txt:>10} | {lg.note}")

    bf_v, bf_w, bf_items, bf_leaves, bf_nodes = solve_brute_force(PROJECTS_N5, W)
    dp_v, dp_w, dp_items, dp_cells = solve_dp(PROJECTS_N5, W)
    gr_v, gr_w, gr_items, gr_steps = solve_greedy(PROJECTS_N5, W)

    print("\nPerbandingan Hasil:")
    print(f"Runut-Balik     : {bt_v} KK, Rp{bt_w} Jt, proyek {bt_items}, {len(bt_logs)} simpul dikunjungi")
    print(f"Brute Force     : {bf_v} KK, Rp{bf_w} Jt, proyek {bf_items}, {bf_leaves} daun ({bf_nodes} simpul pohon)")
    print(f"Program Dinamis : {dp_v} KK, Rp{dp_w} Jt, proyek {dp_items}, {dp_cells} sel tabel")
    print(f"Greedy          : {gr_v} KK, Rp{gr_w} Jt, proyek {gr_items}, {gr_steps} langkah seleksi")
