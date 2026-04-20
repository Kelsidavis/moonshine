"""Use V^flat_{n-1} as warm start: find shift from (V^flat_{n-1}-extended) to V^flat_n.

V^flat has monotonic multiplicities: m_i(n+1) >= m_i(n). So V^flat_n = V^flat_{n-1} + delta
where delta is a non-negative integer vector.

Approach:
1. Take x_prev = V^flat_{n-1} padded to length matching n's merged structure.
2. Solve A * delta = b - A * x_prev = b_diff for non-neg integer delta.
3. V^flat_n = x_prev + delta.

This drastically reduces the scale of numbers in the LP.
"""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")
import time, sys

def solve_incremental(n):
    def log(msg):
        print(msg); sys.stdout.flush()
        with open(f"/tmp/solve_n{n}_incr.log", "a") as f:
            f.write(msg + "\n")
    log(f"=== n={n} incremental ===")

    A, b, merged, j_n, dims = build_system(n)
    nc = len(merged)
    log(f"A: {len(A)}x{nc}")

    # Load V^flat_{n-1}
    data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
    prev_mults = data["grades"][str(n-1)]["multiplicities"]
    # Map prev_mults to merged indices (based on rep[0])
    x_prev = [0] * nc
    for j, (rep, group) in enumerate(merged):
        m = prev_mults.get(str(rep + 1), 0)
        x_prev[j] = int(m)
    log(f"x_prev nonzero: {sum(1 for v in x_prev if v > 0)}")

    # Compute b_diff = b - A * x_prev
    A_sage = matrix(ZZ, A)
    b_sage = vector(ZZ, b)
    x_prev_vec = vector(ZZ, x_prev)
    b_diff = b_sage - A_sage * x_prev_vec
    log(f"b_diff: first 3 = {[int(b_diff[i]) for i in range(3)]}, last = {int(b_diff[-1])}")

    # Now solve A * delta = b_diff for delta >= 0
    t0 = time.time()
    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i, i] != 0)
    log(f"SNF: rank {rank}, {time.time()-t0:.2f}s")

    Ub = U * b_diff
    # Check divisibility
    y_fixed = []
    for i in range(rank):
        q, r = divmod(int(Ub[i]), int(S[i, i]))
        if r != 0:
            log(f"Non-int at row {i}: {int(Ub[i])} / {int(S[i, i])} has r={r}")
            return
        y_fixed.append(q)

    y_padded = y_fixed + [0] * (nc - rank)
    delta_part = V * vector(ZZ, y_padded)
    delta_list = [int(v) for v in delta_part]

    # x_init = x_prev + delta_part
    x_init = [x_prev[j] + delta_list[j] for j in range(nc)]
    neg = sum(1 for v in x_init if v < 0)
    total = sum(x_init[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
    log(f"x_init (prev + delta_part): {neg} neg, total={total}, match={total==j_n}")

    if neg == 0 and total == j_n:
        save_all(n, j_n, merged, x_init)
        log(f"V^flat_{n}: solved directly without LP")
        return

    # Need LP to find non-neg integer shift
    null_basis = V.columns()[rank:]
    N = matrix(ZZ, null_basis).transpose()

    # LLL
    N_lll = N.transpose().LLL().transpose()

    # Check magnitude of delta_list vs x_prev (how far from truth)
    log(f"|x_prev max| = {max(x_prev)}, |delta_list max| = {max(abs(v) for v in delta_list)}")

    from sage.numerical.mip import MixedIntegerLinearProgram, MIPSolverException
    for solver in ["PPL", "GLPK", "Coin"]:
        try:
            t0 = time.time()
            mip = MixedIntegerLinearProgram(maximization=False, solver=solver)
            c_var = mip.new_variable(integer=True, nonnegative=False)
            # We want: x_prev[j] + delta[j] >= 0
            # where delta[j] = delta_list[j] + sum c_k * N_lll[j, k]
            for j in range(nc):
                expr = (x_prev[j] + delta_list[j]) + sum(int(N_lll[j, k]) * c_var[k] for k in range(N_lll.ncols()))
                mip.add_constraint(expr >= 0)
                # Also: VOA monotonicity says m_i(n) >= m_i(n-1) → delta[j] >= 0
                delta_expr = delta_list[j] + sum(int(N_lll[j, k]) * c_var[k] for k in range(N_lll.ncols()))
                mip.add_constraint(delta_expr >= 0)
            mip.set_objective(c_var[0])
            mip.solve()
            c_sol = [int(mip.get_values(c_var[k])) for k in range(N_lll.ncols())]
            log(f"{solver} solved in {time.time()-t0:.2f}s")
            # Assemble
            delta_final = delta_part + N_lll * vector(ZZ, c_sol)
            x_final = [x_prev[j] + int(delta_final[j]) for j in range(nc)]
            neg_f = sum(1 for v in x_final if v < 0)
            total_f = sum(x_final[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
            log(f"FINAL neg={neg_f}, total={total_f}, match={total_f==j_n}")
            if neg_f == 0 and total_f == j_n:
                save_all(n, j_n, merged, x_final)
                log(f"V^flat_{n} saved")
                return
        except MIPSolverException as e:
            log(f"{solver} failed: {str(e)[:100]}")


def save_all(n, j_n, merged, x_list):
    mults = {}
    for j, (rep, group) in enumerate(merged):
        m = x_list[j]
        if m > 0:
            for i in group:
                mults[i + 1] = m
    data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
    data["grades"][str(n)] = {"dim": int(j_n), "multiplicities": {str(k): int(v) for k, v in mults.items()}}
    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(json.dumps(data, indent=2))


args = [a for a in sys.argv if a.isdigit()]
if args:
    for a in args:
        solve_incremental(int(a))
else:
    solve_incremental(29)
