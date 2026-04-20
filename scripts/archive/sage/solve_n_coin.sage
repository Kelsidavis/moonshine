"""Try COIN (CBC) MIP solver, much faster than PPL for large problems."""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")
import time, sys

def solve_coin(n):
    def log(msg):
        print(msg); sys.stdout.flush()
        with open(f"/tmp/solve_n{n}_coin.log", "a") as f:
            f.write(msg + "\n")

    log(f"=== n={n} COIN ===")
    A, b, merged, j_n, dims = build_system(n)
    nc = len(merged)
    log(f"A: {len(A)}x{nc}")

    A_sage = matrix(ZZ, A); b_sage = vector(ZZ, b)
    t0 = time.time()
    S, U, V = A_sage.smith_form()
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i, i] != 0)
    log(f"SNF: rank {rank}, {time.time()-t0:.2f}s")

    Ub = U * b_sage
    y_fixed = [int(Ub[i] / S[i, i]) for i in range(rank)]
    y_padded = y_fixed + [0] * (nc - rank)
    x_int = V * vector(ZZ, y_padded)
    x_list = [int(v) for v in x_int]

    null_basis = V.columns()[rank:]
    N = matrix(ZZ, null_basis).transpose()
    t0 = time.time()
    N_lll = N.transpose().LLL().transpose()
    log(f"LLL: {time.time()-t0:.2f}s")

    # Try CBC/COIN
    from sage.numerical.mip import MixedIntegerLinearProgram, MIPSolverException
    for solver in ["Coin", "GLPK", "PPL"]:
        try:
            t0 = time.time()
            mip = MixedIntegerLinearProgram(maximization=False, solver=solver)
            c_var = mip.new_variable(integer=True, nonnegative=False)
            for j in range(nc):
                rep, group = merged[j]
                gdim = sum(dims[i] for i in group)
                max_m = int(j_n // gdim)
                expr = x_list[j] + sum(int(N_lll[j, k]) * c_var[k] for k in range(N_lll.ncols()))
                mip.add_constraint(expr >= 0)
                # Skip upper-bound; often over-tight or LLL flips signs.
            mip.set_objective(c_var[0])
            mip.solve()
            c_sol = [int(mip.get_values(c_var[k])) for k in range(N_lll.ncols())]
            log(f"{solver} solved: {time.time()-t0:.2f}s")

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
                log(f"V^flat_{n}: {len(mults)} nonzero, chi_16={mults.get(16, 0)}")
                return
            else:
                log(f"{solver} feasible but neg={neg_f}")
        except MIPSolverException as e:
            log(f"{solver} failed: {str(e)[:100]}")
            continue
        except Exception as e:
            log(f"{solver} error: {str(e)[:100]}")
            continue
    log(f"All solvers failed for n={n}")


def save_result(n, j_n, mults):
    data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
    data["grades"][str(n)] = {"dim": int(j_n), "multiplicities": {str(k): int(v) for k, v in mults.items()}}
    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(json.dumps(data, indent=2))


args = [a for a in sys.argv if a.isdigit()]
if args:
    for a in args:
        solve_coin(int(a))
else:
    solve_coin(29)
