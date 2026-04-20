"""Faster n solve: LLL-reduce null basis first for shorter search vectors."""
load("/Users/k/remote/moonshine/scripts/solve_n_sage_common.sage")

import time

def solve_fast(n):
    print(f"=== n={n} ===")
    A, b, merged, j_n, dims = build_system(n)
    print(f"A: {len(A)}x{len(A[0])}")

    A_sage = matrix(ZZ, A)
    b_sage = vector(ZZ, b)

    t0 = time.time()
    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i, i] != 0)
    print(f"SNF: rank {rank}, time {time.time()-t0:.2f}s")

    Ub = U * b_sage
    y_fixed = []
    ok = True
    for i in range(rank):
        s_ii = int(S[i, i])
        ub_i = int(Ub[i])
        q, r = divmod(ub_i, s_ii)
        if r != 0:
            ok = False; break
        y_fixed.append(q)
    if not ok:
        print("  Non-int division")
        return

    nc = len(merged)
    y_padded = y_fixed + [0] * (nc - rank)
    x_int = V * vector(ZZ, y_padded)
    x_list = [int(v) for v in x_int]
    neg = sum(1 for v in x_list if v < 0)

    total = sum(x_list[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
    if total != j_n:
        print(f"  dim mismatch: {total}")
        return

    if neg == 0:
        mults = build_mults(merged, x_list)
        save_result(n, j_n, mults)
        print(f"  V^flat_{n}: {len(mults)} nonzero, chi_16={mults.get(16, 0)}")
        return

    # LLL-reduce null basis
    null_basis = V.columns()[rank:]
    N = matrix(ZZ, null_basis).transpose()
    t0 = time.time()
    N_lll = N.transpose().LLL().transpose()
    print(f"  LLL: {time.time()-t0:.2f}s")

    # Try MIP with GLPK first (faster for smaller entries after LLL)
    from sage.numerical.mip import MixedIntegerLinearProgram, MIPSolverException
    t0 = time.time()
    for solver_name in ["GLPK", "PPL"]:
        try:
            print(f"  Trying {solver_name}...")
            mip = MixedIntegerLinearProgram(maximization=False, solver=solver_name)
            c_var = mip.new_variable(integer=True, nonnegative=False)
            for i in range(N_lll.nrows()):
                expr = x_list[i] + sum(int(N_lll[i, k]) * c_var[k] for k in range(N_lll.ncols()))
                mip.add_constraint(expr >= 0)
            mip.set_objective(c_var[0])
            mip.solve()
            c_sol = [int(mip.get_values(c_var[k])) for k in range(N_lll.ncols())]
            print(f"    {solver_name} solved: {time.time()-t0:.2f}s")
            x_final = x_int + N_lll * vector(ZZ, c_sol)
            x_list_final = [int(v) for v in x_final]
            neg_final = sum(1 for v in x_list_final if v < 0)
            total_final = sum(x_list_final[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
            if neg_final == 0 and total_final == j_n:
                mults = build_mults(merged, x_list_final)
                save_result(n, j_n, mults)
                print(f"  V^flat_{n}: {len(mults)} nonzero, chi_16={mults.get(16,0)}")
                return
        except MIPSolverException as e:
            print(f"    {solver_name} failed: {e}")
            continue
        except Exception as e:
            print(f"    {solver_name} error: {e}")
            continue
    print(f"  All solvers failed for n={n}")


def build_mults(merged, x_list):
    mults = {}
    for j, (rep, group) in enumerate(merged):
        m = x_list[j]
        if m > 0:
            for i in group:
                mults[i + 1] = m
    return mults


def save_result(n, j_n, mults):
    data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
    data["grades"][str(n)] = {
        "dim": int(j_n),
        "multiplicities": {str(k): int(v) for k, v in mults.items()},
    }
    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(json.dumps(data, indent=2))


import sys
args = [a for a in sys.argv if a.isdigit()]
if args:
    for a in args:
        solve_fast(int(a))
else:
    solve_fast(28)
