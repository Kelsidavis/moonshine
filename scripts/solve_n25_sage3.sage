"""Find non-negative V^flat_25: search integer null lattice with LLL + LP."""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")

import time

def solve_full():
    n = 25
    A, b, merged, j_n, dims = build_system(n)

    A_sage = matrix(ZZ, A)
    b_sage = vector(ZZ, b)

    t0 = time.time()
    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i,i] != 0)
    print(f"SNF done: rank {rank}, time {time.time()-t0:.2f}s")

    # Compute y such that S*y = U*b with y_i = (Ub)_i / S[i,i] for i < rank, y_i = 0 for i >= rank
    Ub = U * b_sage
    y = [int(Ub[i] / S[i, i]) for i in range(rank)] + [0] * (140 - rank)
    x_int = V * vector(ZZ, y)
    x_list = [int(v) for v in x_int]
    print(f"x_int with free=0: {sum(1 for v in x_list if v < 0)} negatives")

    # Null basis over Z: columns of V for indices >= rank
    null_cols = [V.column(i) for i in range(rank, V.ncols())]
    N = matrix(ZZ, null_cols).transpose()  # 140 x 47
    print(f"Null basis shape: {N.nrows()}x{N.ncols()}")

    # LLL reduce the null basis for shorter vectors
    t0 = time.time()
    N_lll = N.transpose().LLL().transpose()  # LLL works on rows; transpose to reduce cols
    print(f"LLL: {time.time()-t0:.2f}s")

    # Use MixedIntegerLinearProgram to find integer combination c ∈ Z^47 such that
    # x_list + N * c ≥ 0 componentwise (and minimize some objective to get small values)
    t0 = time.time()
    from sage.numerical.mip import MixedIntegerLinearProgram
    mip = MixedIntegerLinearProgram(maximization=False, solver="GLPK")
    # 47 integer variables c_i
    c = [mip.new_variable(integer=True, nonnegative=False)[i] for i in range(N_lll.ncols())]
    # For each i in 0..139: x_list[i] + Σ_k N_lll[i,k] * c[k] >= 0
    for i in range(N_lll.nrows()):
        expr = x_list[i] + sum(int(N_lll[i, k]) * c[k] for k in range(N_lll.ncols()))
        mip.add_constraint(expr >= 0)
    # Minimize something — e.g., sum of x's (which is fixed up to null shifts that don't affect total dim)
    # Actually constant total_dim = j_n, so anything works. Minimize sum of |c|'s for "smallness".
    # Use sum of abs values via auxiliary variables.
    mip.set_objective(sum(c))

    try:
        mip.solve()
        c_sol = [int(mip.get_values(c[k])) for k in range(N_lll.ncols())]
        print(f"LP solve: {time.time()-t0:.2f}s")
        print(f"c solution (first 10): {c_sol[:10]}")

        # Compute final x
        x_final = x_int + N_lll * vector(ZZ, c_sol)
        x_list_final = [int(v) for v in x_final]
        neg = sum(1 for v in x_list_final if v < 0)
        total = sum(x_list_final[j] * sum(dims[i] for i in merged[j][1]) for j in range(len(merged)))
        print(f"FINAL: neg={neg}, total={total}, match={total==j_n}")

        if neg == 0 and total == j_n:
            mults = {}
            for j, (rep, group) in enumerate(merged):
                m = x_list_final[j]
                if m > 0:
                    for i in group:
                        mults[i + 1] = m
            print(f"V^flat_25: {len(mults)} nonzero, chi_16={mults.get(16, 0)}, chi_17={mults.get(17, 0)}")

            # Save
            data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
            data["grades"]["25"] = {"dim": int(j_n), "multiplicities": {str(k): int(v) for k, v in mults.items()}}
            (ROOT / "data/v_flat_multiplicities_extended.json").write_text(json.dumps(data, indent=2))
            print("Saved V^flat_25")
    except Exception as e:
        print(f"LP failed: {e}")

solve_full()
