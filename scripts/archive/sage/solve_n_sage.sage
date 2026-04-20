"""Solve V^flat_n for arbitrary n via Sage SNF + PPL integer LP.

Usage: sage scripts/solve_n_sage.sage <n>
"""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")

import time

def solve_one(n):
    print(f"=== n={n} ===")
    A, b, merged, j_n, dims = build_system(n)
    if len(A[0]) == 0:
        print("No merged groups; skipping.")
        return
    print(f"A: {len(A)}x{len(A[0])}, j_n digits={len(str(j_n))-1}")

    A_sage = matrix(ZZ, A)
    b_sage = vector(ZZ, b)

    t0 = time.time()
    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i, i] != 0)
    print(f"SNF: rank {rank}, time {time.time()-t0:.2f}s")

    # Check diagonal: any entry > 1 means integer constraint
    diag_gt_1 = [(i, int(S[i, i])) for i in range(rank) if S[i, i] != 1]
    if diag_gt_1:
        print(f"WARNING: non-unit diagonal entries: {diag_gt_1[:5]}")

    Ub = U * b_sage
    # Check consistency for rows past rank
    for i in range(rank, len(Ub)):
        if int(Ub[i]) != 0:
            print(f"  INCONSISTENT: row {i} has Ub={int(Ub[i])} but S diagonal is 0")
            return

    # For i < rank: y_i = Ub[i] / S[i, i]
    y_fixed = []
    for i in range(rank):
        s_ii = int(S[i, i])
        ub_i = int(Ub[i])
        q, r = divmod(ub_i, s_ii)
        if r != 0:
            print(f"  NON-INT: row {i} Ub={ub_i}, S={s_ii}, r={r}")
            return
        y_fixed.append(q)

    # Particular x = V * [y_fixed; 0...0]
    nc = len(merged)
    y_padded = y_fixed + [0] * (nc - rank)
    x_int = V * vector(ZZ, y_padded)
    x_list = [int(v) for v in x_int]
    neg_init = sum(1 for v in x_list if v < 0)

    # Total dim check
    total = sum(x_list[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
    if total != j_n:
        print(f"  DIM MISMATCH: {total} vs {j_n}")
        return
    print(f"  Initial: {neg_init} negatives, dim matches")

    if neg_init == 0:
        # Lucky — already non-negative
        mults = {}
        for j, (rep, group) in enumerate(merged):
            m = x_list[j]
            if m > 0:
                for i in group:
                    mults[i + 1] = m
        print(f"  V^flat_{n}: {len(mults)} nonzero")
        save_result(n, j_n, mults)
        return

    # Need integer shift via null basis (last nc-rank cols of V)
    null_basis = V.columns()[rank:]
    N = matrix(ZZ, null_basis).transpose()  # nc x (nc-rank)
    print(f"  Null basis: {N.nrows()}x{N.ncols()}")

    # Integer LP via PPL
    t0 = time.time()
    from sage.numerical.mip import MixedIntegerLinearProgram
    try:
        mip = MixedIntegerLinearProgram(maximization=False, solver="PPL")
        c_var = mip.new_variable(integer=True, nonnegative=False)
        for i in range(N.nrows()):
            expr = x_list[i] + sum(int(N[i, k]) * c_var[k] for k in range(N.ncols()))
            mip.add_constraint(expr >= 0)
        mip.set_objective(c_var[0])
        mip.solve()
        c_sol = [int(mip.get_values(c_var[k])) for k in range(N.ncols())]
        print(f"  PPL solve: {time.time()-t0:.2f}s")
        x_final = x_int + N * vector(ZZ, c_sol)
        x_list_final = [int(v) for v in x_final]
        neg_final = sum(1 for v in x_list_final if v < 0)
        total_final = sum(x_list_final[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
        print(f"  FINAL: {neg_final} negatives, total={total_final}")
        if neg_final == 0 and total_final == j_n:
            mults = {}
            for j, (rep, group) in enumerate(merged):
                m = x_list_final[j]
                if m > 0:
                    for i in group:
                        mults[i + 1] = m
            print(f"  V^flat_{n}: {len(mults)} nonzero, chi_16={mults.get(16, 0)}, chi_17={mults.get(17, 0)}")
            save_result(n, j_n, mults)
    except Exception as e:
        print(f"  PPL failed: {e}")


def save_result(n, j_n, mults):
    data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
    data["grades"][str(n)] = {
        "dim": int(j_n),
        "multiplicities": {str(k): int(v) for k, v in mults.items()},
    }
    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(json.dumps(data, indent=2))
    print(f"  Saved V^flat_{n}")


# Parse argument
import sys
args = [a for a in sys.argv if a.isdigit() or (a.startswith("-") and a[1:].isdigit())]
if args:
    for a in args:
        solve_one(int(a))
else:
    # Default: try n=26
    solve_one(26)
