"""Sage: solve Ax = b over Z via Smith Normal Form with transformations."""
load("/Users/k/remote/moonshine/scripts/solve_n25_sage.sage")

import time

def solve_integer():
    n = 25
    A, b, merged, j_n, dims = build_system(n)
    print(f"n={n}: {len(A)}x{len(A[0])}")

    A_sage = matrix(ZZ, A)
    b_sage = vector(ZZ, b)

    # Smith Normal Form: U * A * V = S
    t0 = time.time()
    S, U, V = A_sage.smith_form()
    print(f"SNF: {time.time()-t0:.2f}s, S shape {S.nrows()}x{S.ncols()}")
    print(f"S diagonal entries: {[int(S[i,i]) for i in range(min(S.nrows(), S.ncols())) if S[i,i] != 0][:10]}")

    # Check S is diagonal
    rank = sum(1 for i in range(min(S.nrows(), S.ncols())) if S[i,i] != 0)
    print(f"Rank: {rank}")

    # Solve: Ax = b ⟺ U A V (V^{-1} x) = U b ⟺ S y = Ub  where y = V^{-1} x
    Ub = U * b_sage
    print(f"Ub computed")

    # For i with S[i,i] != 0: y_i = (Ub)_i / S[i,i], must be integer
    # For i with S[i,i] == 0 (i.e., past rank), (Ub)_i must be 0 for consistency
    y = []
    consistent = True
    for i in range(rank):
        s_ii = int(S[i, i])
        ub_i = int(Ub[i])
        q, r = divmod(ub_i, s_ii)
        if r != 0:
            print(f"  Row {i}: (Ub)={ub_i} not divisible by S={s_ii}")
            consistent = False
            break
        y.append(q)
    for i in range(rank, len(Ub)):
        if int(Ub[i]) != 0:
            print(f"  Row {i}: (Ub)={int(Ub[i])} should be 0 for consistency")
            consistent = False
            break

    if consistent:
        # y is 'rank' long. Extend with 0 for the free variables of y (those corresponding to zero diagonal of S)
        # Actually S is not necessarily square. If A is 94x140, U is 94x94, V is 140x140.
        # S has shape 94x140.
        # Ax = b → S y = Ub where y = V^{-1} x (length 140).
        # For i < 94: S[i,i] * y_i + (off-diag terms) = (Ub)_i. But S is DIAGONAL, so only S[i,i]*y_i.
        # So y_0..y_{rank-1} determined, y_{rank}..y_{139} FREE.
        # Set free y to 0.
        y_full = y + [0] * (140 - rank)
        y_vec = vector(ZZ, y_full)
        x_int = V * y_vec

        x_list = [int(v) for v in x_int]
        neg = sum(1 for v in x_list if v < 0)
        total = sum(x_list[j] * sum(dims[i] for i in merged[j][1]) for j in range(len(merged)))
        print(f"negative: {neg}, total_dim: {total}, j_n: {j_n}, match: {total == j_n}")

        if neg == 0 and total == j_n:
            # Extract multiplicities
            mults = {}
            for j, (rep, group) in enumerate(merged):
                m = x_list[j]
                if m > 0:
                    for i in group:
                        mults[i + 1] = m
            print(f"V^flat_{n}: {len(mults)} nonzero, chi_16={mults.get(16, 0)}, chi_17={mults.get(17, 0)}")

            # Save
            data = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())
            data["grades"][str(n)] = {"dim": int(j_n), "multiplicities": {str(k): int(v) for k, v in mults.items()}}
            (ROOT / "data/v_flat_multiplicities_extended.json").write_text(json.dumps(data, indent=2))
            print(f"Saved V^flat_{n}")
        elif neg > 0:
            print(f"x has negative entries; need non-trivial free y values")
            # Search small integer shifts of the free y's to make x_list non-negative
            # Free y's are y[rank..139] (length 140-rank = 47)
            print(f"Free y dimension: {140 - rank}")

solve_integer()
