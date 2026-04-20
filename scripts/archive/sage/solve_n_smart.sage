"""Smart solver: pre-reduce by dimension bounds, then LP on small subsystem."""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")

import time

def solve_smart(n):
    import sys
    def log(msg):
        print(msg)
        sys.stdout.flush()
        with open(f"/tmp/solve_n{n}.log", "a") as f:
            f.write(msg + "\n")
    log(f"=== n={n} ===")
    A, b, merged, j_n, dims = build_system(n)
    nc = len(merged)
    print(f"A: {len(A)}x{nc}")

    A_sage = matrix(ZZ, A)
    b_sage = vector(ZZ, b)

    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i, i] != 0)
    Ub = U * b_sage
    y_fixed = []
    for i in range(rank):
        q, r = divmod(int(Ub[i]), int(S[i, i]))
        if r != 0:
            log(f"  non-int fail at row {i}"); return
        y_fixed.append(q)

    y_padded = y_fixed + [0] * (nc - rank)
    x_int = V * vector(ZZ, y_padded)
    x_list = [int(v) for v in x_int]
    neg = sum(1 for v in x_list if v < 0)
    total = sum(x_list[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
    log(f"  Initial: {neg} neg, dim_match={total==j_n}")

    if neg == 0 and total == j_n:
        mults = {i+1: x_list[j] for j, (rep, group) in enumerate(merged) for i in group if x_list[j] > 0}
        save_result(n, j_n, mults)
        log(f"  V^flat_{n}: {len(mults)} nonzero")
        return

    # Null basis
    null_basis = V.columns()[rank:]
    N = matrix(ZZ, null_basis).transpose()
    log(f"  Null basis: {N.nrows()}x{N.ncols()}")

    # LLL-reduce basis
    N_lll = N.transpose().LLL().transpose()
    log(f"  After LLL")

    # Setup LP
    from sage.numerical.mip import MixedIntegerLinearProgram, MIPSolverException
    t0 = time.time()

    # Use MixedIntegerLinearProgram with constraint bounds from dim
    # For each merged group j, compute max_m_j = j_n / group_dim
    # x[j] ∈ [0, max_m_j]
    mip = MixedIntegerLinearProgram(maximization=False, solver="PPL")
    c_var = mip.new_variable(integer=True, nonnegative=False)
    # Constraints: x_list[j] + sum N_lll[j,k] * c[k] ∈ [0, max_m_j]
    for j in range(nc):
        rep, group = merged[j]
        gdim = sum(dims[i] for i in group)
        max_m = int(j_n // gdim)
        expr = x_list[j] + sum(int(N_lll[j, k]) * c_var[k] for k in range(N_lll.ncols()))
        mip.add_constraint(expr >= 0)
        mip.add_constraint(expr <= max_m)  # NEW: upper bound from dim
    mip.set_objective(c_var[0])
    try:
        mip.solve()
        c_sol = [int(mip.get_values(c_var[k])) for k in range(N_lll.ncols())]
        log(f"  PPL with bounds: {time.time()-t0:.2f}s")
        x_final = x_int + N_lll * vector(ZZ, c_sol)
        x_list_final = [int(v) for v in x_final]
        neg_f = sum(1 for v in x_list_final if v < 0)
        total_f = sum(x_list_final[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
        if neg_f == 0 and total_f == j_n:
            mults = {}
            for j, (rep, group) in enumerate(merged):
                m = x_list_final[j]
                if m > 0:
                    for i in group:
                        mults[i + 1] = m
            save_result(n, j_n, mults)
            log(f"  V^flat_{n}: {len(mults)} nonzero, chi_16={mults.get(16, 0)}")
        else:
            log(f"  Failed: neg={neg_f}, total={total_f}")
    except MIPSolverException as e:
        log(f"  PPL infeasible: {e}")


def save_result(n, j_n, mults):
    data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
    data["grades"][str(n)] = {"dim": int(j_n), "multiplicities": {str(k): int(v) for k, v in mults.items()}}
    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(json.dumps(data, indent=2))


import sys
args = [a for a in sys.argv if a.isdigit()]
if args:
    for a in args:
        solve_smart(int(a))
else:
    solve_smart(29)
