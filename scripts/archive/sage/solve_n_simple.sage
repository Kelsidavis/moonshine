"""Simplest approach: solve_right gives rational solution. Use Babai on null basis for rounding.

Key: A.solve_right(b) gives x_rat with "small" denominators (O(det(A_sub))),
not the astronomical ~10^96 that SNF returns. Then LLL + rounding finds integer V^flat_n.
"""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")
import time, sys

def solve_simple(n):
    def log(msg):
        print(msg); sys.stdout.flush()
        with open(f"/tmp/solve_n{n}_simple.log", "a") as f:
            f.write(msg + "\n")
    log(f"=== n={n} simple ===")

    A, b, merged, j_n, dims = build_system(n)
    nc = len(merged)

    A_sage = matrix(ZZ, A); b_sage = vector(ZZ, b)

    # Rational particular solution via solve_right
    t0 = time.time()
    x_rat = A_sage.solve_right(b_sage)
    log(f"solve_right: {time.time()-t0:.2f}s")
    # x_rat is rational 140-vec
    # Check if integer
    all_int = all(v in ZZ for v in x_rat)
    log(f"x_rat all integer: {all_int}")
    denoms = set()
    for v in x_rat:
        if hasattr(v, "denom"):
            denoms.add(int(v.denom()))
    log(f"x_rat denominators: max={max(denoms) if denoms else 1}")

    # Get integer null basis
    # Use SNF to get null basis (columns rank..N-1 of V from smith_form)
    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i, i] != 0)
    null_basis = V.columns()[rank:]
    N = matrix(ZZ, null_basis).transpose()
    log(f"Null basis: {N.nrows()}x{N.ncols()}")

    # Round x_rat to nearest integer via null-space adjustment
    # For any lattice L ⊂ R^n, closest integer point in x_rat + L can be found via Babai.
    # x_final = x_rat + sum c_k * n_k for c_k ∈ Q such that all entries integer.

    # Denominator D
    from math import gcd
    from functools import reduce
    def lcm(a, b): return a * b // gcd(a, b) if a and b else 0
    D = reduce(lcm, denoms, 1)
    log(f"LCM denom: {D}, digits: {len(str(D))}")

    # D * x_rat is integer. x_true = x_rat + (1/D) * (some integer in N * Z^47 s.t. D-divisible result)
    # Equivalently: find c ∈ Z^47 such that D * N * c ≡ -D * (x_rat - floor(x_rat)) (mod D)
    # Rewriting: D * N * c = -D * fractional_part_vector + D * integer_vector

    # Actually simpler: work with D * x_rat (integer) and find integer shift in D * N-lattice such that result is D-divisible.
    # D * x_final = D * x_rat + D * N * (c/D) ... not quite.

    # Simpler formulation: find integer c such that D * x_rat - N * c is D-divisible
    # Then (D*x_rat - N*c) / D is integer.

    # Setup: N * c ≡ D * x_rat (mod D) componentwise
    D_x_rat = vector(ZZ, [int(D * v) for v in x_rat])

    # Solve N * c ≡ D_x_rat (mod D) for integer c
    # This is 163 congruences in 47 unknowns mod D
    # Use flint for HNF

    # Or: use sage's modular arithmetic
    from sage.matrix.matrix_space import MatrixSpace
    Zmod = Integers(D)
    N_mod = matrix(Zmod, N)
    target_mod = vector(Zmod, D_x_rat)

    try:
        t0 = time.time()
        c_mod = N_mod.solve_right(target_mod)
        log(f"Mod-D solve: {time.time()-t0:.2f}s")
        # c_mod is vector over Zmod — lift to Z
        c_int = vector(ZZ, [int(c_mod[k]) for k in range(len(c_mod))])
        # Verify: N * c_int ≡ D_x_rat (mod D)
        Nc = N * c_int
        resid = D_x_rat - Nc
        all_D_div = all(int(v) % D == 0 for v in resid)
        log(f"N*c ≡ D*x_rat mod D: {all_D_div}")

        if all_D_div:
            # x_final = (D*x_rat - N*c_int) / D + N*c_int/D ?? Wait.
            # Let me redo: we want x_int such that A*x_int = b and x_int integer.
            # x_rat satisfies A*x_rat = b. x_int = x_rat + shift where shift ∈ null_Q(A).
            # shift = sum_k (c_k / D) * n_k (rational).
            # For x_int integer: each entry of x_rat + shift is integer.
            # x_rat[i] + (1/D) * sum_k c_k * N[i, k] is integer
            # ⟺ D * x_rat[i] + sum_k c_k * N[i, k] ≡ 0 (mod D)
            # ⟺ N * c ≡ -D * x_rat (mod D)

            # I coded target_mod = +D_x_rat. Let me fix: should be -D_x_rat.
            pass

        # Redo with correct sign
        target_mod_neg = vector(Zmod, [-v for v in D_x_rat])
        c_mod = N_mod.solve_right(target_mod_neg)
        c_int = vector(ZZ, [int(c_mod[k]) for k in range(len(c_mod))])
        Nc = N * c_int
        # For each i: D_x_rat[i] + Nc[i] should be divisible by D
        resid = [int(D_x_rat[k]) + int(Nc[k]) for k in range(nc)]
        all_D_div = all(r % D == 0 for r in resid)
        log(f"Corrected: {all_D_div}")

        if all_D_div:
            # x_int = (D * x_rat + N * c_int) / D
            x_int_list = [r // D for r in resid]
            neg = sum(1 for v in x_int_list if v < 0)
            total = sum(x_int_list[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
            log(f"x_int: neg={neg}, total={total}, match={total==j_n}")

            if neg == 0 and total == j_n:
                save_all(n, j_n, merged, x_int_list)
                log(f"V^flat_{n} saved")
                return

            # Shift for non-neg via LP on null basis
            from sage.numerical.mip import MixedIntegerLinearProgram, MIPSolverException
            for solver in ["Coin", "GLPK", "PPL"]:
                try:
                    t0 = time.time()
                    mip = MixedIntegerLinearProgram(maximization=False, solver=solver)
                    d_var = mip.new_variable(integer=True, nonnegative=False)
                    for j in range(nc):
                        expr = x_int_list[j] + sum(int(N[j, k]) * d_var[k] for k in range(N.ncols()))
                        mip.add_constraint(expr >= 0)
                    mip.set_objective(d_var[0])
                    mip.solve()
                    d_sol = [int(mip.get_values(d_var[k])) for k in range(N.ncols())]
                    log(f"{solver} non-neg shift: {time.time()-t0:.2f}s, d_max_abs={max(abs(v) for v in d_sol)}")
                    x_list_final = [x_int_list[j] + sum(int(N[j, k]) * d_sol[k] for k in range(N.ncols())) for j in range(nc)]
                    neg_f = sum(1 for v in x_list_final if v < 0)
                    total_f = sum(x_list_final[j] * sum(dims[i] for i in merged[j][1]) for j in range(nc))
                    log(f"FINAL: neg={neg_f}, total={total_f}, match={total_f==j_n}")
                    if neg_f == 0 and total_f == j_n:
                        save_all(n, j_n, merged, x_list_final)
                        log(f"V^flat_{n} saved")
                        return
                except MIPSolverException as e:
                    log(f"{solver} failed: {str(e)[:100]}")
    except Exception as e:
        log(f"Error: {str(e)[:200]}")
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
        solve_simple(int(a))
else:
    solve_simple(29)
