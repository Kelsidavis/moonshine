"""Try PPL (Parma Polyhedra Library) as integer LP solver — handles big ints."""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")

import time

def solve_full():
    n = 25
    A, b, merged, j_n, dims = build_system(n)

    A_sage = matrix(ZZ, A)
    b_sage = vector(ZZ, b)

    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i,i] != 0)

    Ub = U * b_sage
    y_fixed = [int(Ub[i] / S[i, i]) for i in range(rank)]

    # x_part = V * [y_fixed; 0...0]
    x_part = V.columns()[:rank]
    x_int = sum(int(y_fixed[k]) * x_part[k] for k in range(rank))
    x_list = list(x_int)
    print(f"Initial negatives: {sum(1 for v in x_list if v < 0)}")
    print(f"Negative magnitudes range: min={int(min([v for v in x_list if v<0], default=0))}, count neg={sum(1 for v in x_list if v<0)}")
    print(f"Positive magnitudes range: max={int(max(x_list))}")

    # Null basis: last 47 cols of V
    null_basis = V.columns()[rank:]  # list of 47 vectors of length 140
    N = matrix(ZZ, null_basis).transpose()  # 140 x 47
    print(f"N shape: {N.nrows()}x{N.ncols()}")

    # Use PPL with PPL solver (handles exact integer)
    from sage.numerical.mip import MixedIntegerLinearProgram

    # Try both GLPK (might fail on big ints) and PPL (exact)
    for solver_name in ["PPL", "GLPK"]:
        try:
            print(f"\nTrying solver: {solver_name}")
            t0 = time.time()
            mip = MixedIntegerLinearProgram(maximization=False, solver=solver_name)
            c_var = mip.new_variable(integer=True, nonnegative=False)
            # Constraints: x_list[i] + Σ N[i,k] c[k] >= 0
            for i in range(len(x_list)):
                expr = int(x_list[i]) + sum(int(N[i, k]) * c_var[k] for k in range(N.ncols()))
                mip.add_constraint(expr >= 0)
            # Minimize sum of |c| — but MILP can't handle abs directly; minimize sum c (with c unbounded)
            # Use nonneg helper: c_plus - c_minus
            # For simplicity, just set trivial objective (find ANY feasible)
            mip.set_objective(c_var[0])  # doesn't really matter
            mip.solve()
            c_sol = [int(mip.get_values(c_var[k])) for k in range(N.ncols())]
            print(f"  solved in {time.time()-t0:.2f}s")
            print(f"  c values (first 5): {c_sol[:5]}, range [{min(c_sol)}, {max(c_sol)}]")

            # Build final x
            x_final = x_int + N * vector(ZZ, c_sol)
            x_list_final = [int(v) for v in x_final]
            neg = sum(1 for v in x_list_final if v < 0)
            total = sum(x_list_final[j] * sum(dims[i] for i in merged[j][1]) for j in range(len(merged)))
            print(f"  FINAL: neg={neg}, total={total}, match={total==j_n}")

            if neg == 0 and total == j_n:
                mults = {}
                for j, (rep, group) in enumerate(merged):
                    m = x_list_final[j]
                    if m > 0:
                        for i in group:
                            mults[i + 1] = m
                print(f"  V^flat_25: {len(mults)} nonzero, chi_16={mults.get(16, 0)}, chi_17={mults.get(17, 0)}")
                data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
                data["grades"]["25"] = {"dim": int(j_n), "multiplicities": {str(k): int(v) for k, v in mults.items()}}
                (ROOT / "data/v_flat_multiplicities_extended.json").write_text(json.dumps(data, indent=2))
                print("  Saved V^flat_25")
                return
        except Exception as e:
            print(f"  {solver_name} failed: {e}")

solve_full()
