"""CVP-based approach: find integer V^flat_n close to V^flat_{n-1} extended.

V^flat_n lies in the affine lattice { x_0 + Z-span(null_basis) : integer points }.
The true V^flat_n is close to V^flat_{n-1} (small delta by VOA growth).

Find closest lattice point to x_prev using LLL + Babai rounding.
"""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")
import time, sys

def solve_cvp(n):
    def log(msg):
        print(msg); sys.stdout.flush()
        with open(f"/tmp/solve_n{n}_cvp.log", "a") as f:
            f.write(msg + "\n")
    log(f"=== n={n} CVP ===")

    A, b, merged, j_n, dims = build_system(n)
    nc = len(merged)
    log(f"A: {len(A)}x{nc}")

    # x_prev = V^flat_{n-1} extended to n
    data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
    prev_mults = data["grades"][str(n-1)]["multiplicities"]
    x_prev = [int(prev_mults.get(str(rep + 1), 0)) for (rep, _) in merged]
    log(f"x_prev: max={max(x_prev)}, nonzero={sum(1 for v in x_prev if v > 0)}")

    A_sage = matrix(ZZ, A); b_sage = vector(ZZ, b)

    # Particular integer solution to A x = b
    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i, i] != 0)
    Ub = U * b_sage
    y_fixed = [int(Ub[i] / S[i, i]) for i in range(rank)]
    y_padded = y_fixed + [0] * (nc - rank)
    x_part = V * vector(ZZ, y_padded)
    log(f"SNF+x_part: max={max(abs(int(v)) for v in x_part)}")

    # Integer null basis
    null_basis = V.columns()[rank:]
    N = matrix(ZZ, null_basis).transpose()  # nc x (nc-rank)
    log(f"N: {N.nrows()}x{N.ncols()}")

    # LLL-reduce
    t0 = time.time()
    N_lll = N.transpose().LLL().transpose()
    log(f"LLL: {time.time()-t0:.2f}s")

    # Babai CVP: find integer c such that x_part + N_lll * c is close to x_prev
    # Equivalent: minimize ||N_lll * c - (x_prev - x_part)||
    # Solve rational system: find real c_rational ≈ N_lll^+ * (x_prev - x_part)
    # Then round to integer.

    target = vector(ZZ, x_prev) - x_part  # target shift
    log(f"target: max={max(abs(int(v)) for v in target)}")

    # Use Sage's solve_right for least-squares fit
    # N_lll * c = target over Q (47 unknowns, 163 equations — overdetermined)
    t0 = time.time()
    # For LLL basis B, Babai: c = round(B^T (BB^T)^{-1} target)
    # Or use closest_vector from a lattice

    # Stack N_lll columns to form lattice basis (as rows for sage)
    basis_rows = [N_lll.column(k) for k in range(N_lll.ncols())]
    L = matrix(ZZ, [list(row) for row in basis_rows])  # 47 x 163 (each row is a basis vector)

    # Use sage's IntegerLattice
    try:
        from sage.modules.free_module_integer import IntegerLattice
        IL = IntegerLattice(L, lll_reduce=False)
        # Find integer combo ≈ target
        cvp = IL.closest_vector(vector(ZZ, target))
        log(f"CVP: {time.time()-t0:.2f}s")
        # cvp should be close to target; extract c from cvp
        # cvp = Σ c_k * basis_row_k; we need c_k
        # Use basis matrix solve: L^T * c = cvp^T
        c = L.solve_left(cvp)
        c_int = [int(v) for v in c]
        log(f"c_int: {c_int[:5]}... max_abs={max(abs(v) for v in c_int)}")

        # Construct x_final
        x_final = x_part + N_lll * vector(ZZ, c_int)
        x_list = [int(v) for v in x_final]
        neg = sum(1 for v in x_list if v < 0)
        total = sum(x_list[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
        log(f"FIRST ATTEMPT: neg={neg}, match={total==j_n}")

        if neg == 0 and total == j_n:
            save_all(n, j_n, merged, x_list)
            log(f"V^flat_{n} saved")
            return

        # If not immediate, try small perturbations
        log(f"First attempt had {neg} negatives; trying perturbations...")
        # Use PPL with BOUNDED search now that we have a good starting point
        from sage.numerical.mip import MixedIntegerLinearProgram, MIPSolverException
        for solver in ["Coin", "GLPK", "PPL"]:
            try:
                t0 = time.time()
                mip = MixedIntegerLinearProgram(maximization=False, solver=solver)
                d_var = mip.new_variable(integer=True, nonnegative=False)  # perturbation from c
                for j in range(nc):
                    # x[j] = x_list[j] + sum_k N_lll[j,k] * d_var[k]
                    expr = x_list[j] + sum(int(N_lll[j, k]) * d_var[k] for k in range(N_lll.ncols()))
                    mip.add_constraint(expr >= 0)
                mip.set_objective(d_var[0])
                mip.solve()
                d_sol = [int(mip.get_values(d_var[k])) for k in range(N_lll.ncols())]
                log(f"{solver} perturbation solved: {time.time()-t0:.2f}s, d_max_abs={max(abs(v) for v in d_sol)}")
                x_final2 = x_final + N_lll * vector(ZZ, d_sol)
                x_list2 = [int(v) for v in x_final2]
                neg2 = sum(1 for v in x_list2 if v < 0)
                total2 = sum(x_list2[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
                log(f"After {solver}: neg={neg2}, total={total2}, match={total2==j_n}")
                if neg2 == 0 and total2 == j_n:
                    save_all(n, j_n, merged, x_list2)
                    log(f"V^flat_{n} saved")
                    return
            except MIPSolverException as e:
                log(f"{solver} failed: {str(e)[:100]}")
    except Exception as e:
        log(f"CVP error: {str(e)[:200]}")
        import traceback
        traceback.print_exc()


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
        solve_cvp(int(a))
else:
    solve_cvp(29)
