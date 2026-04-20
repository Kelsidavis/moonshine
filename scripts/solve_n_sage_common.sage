"""Sage script to solve integer linear system for V^flat_25.

Run: sage scripts/solve_n25_sage.sage

Uses Sage's native integer linear algebra: solve_right over Z
and Smith normal form with transformation matrices.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path("/Users/k/remote/moonshine")
sys.path.insert(0, str(ROOT / "scripts"))

# Rebuild the system (same as derive_v_flat_hnf.build_system)
OUR_CLASSES = [
    "1A","2A","2B","3A","3B","4A","4B","4D","5A","5B",
    "6A","6B","6C","6D","6E","6F","7A","7B",
    "8A","8B","8D","8E","8F","9A","9B",
    "10B","10C","10D","10E",
    "12A","12B","12E","12F","12G","12H","12I","12J",
    "13A","13B","14B","14C","15B","15C","15D",
    "16A","16B","16C",
    "18A","18B","18C","18D","18E",
    "20A","20C","20D","20E","20F",
    "21B","21D","22B",
    "24A","24B","24C","24D","24F","24G","24H","24I","24J",
    "26B","28B","28C",
    "30A","30C","30D","30E","30F","30G",
    "32A","32B",
    "33A","35B","36A","36B","36C","36D","39C","39D",
    "40B","42B","44A","45A","46B","57A","66B",
]
GAP_MAPPING = {
    "1A":"1a","2A":"2a","2B":"2b","3A":"3a","3B":"3b",
    "4A":"4a","4B":"4c","4D":"4d","5A":"5a","5B":"5b",
    "6A":"6a","6B":"6b","6C":"6c","6D":"6d","6E":"6e","6F":"6f",
    "7A":"7a","7B":"7b",
    "8A":"8a","8B":"8b","8D":"8d","8E":"8e","8F":"8f",
    "9A":"9a","9B":"9b",
    "10B":"10b","10C":"10c","10D":"10d","10E":"10e",
    "12A":"12a","12B":"12b","12E":"12e","12F":"12f",
    "12G":"12g","12H":"12h","12I":"12i","12J":"12j",
    "13A":"13a","13B":"13b","14B":"14b","14C":"14c",
    "15B":"15b","15C":"15c","15D":"15d",
    "16A":"16a","16B":"16b","16C":"16c",
    "18A":"18a","18B":"18b","18C":"18c","18D":"18d","18E":"18e",
    "20A":"20a","20C":"20c","20D":"20d","20E":"20e","20F":"20f",
    "21B":"21b","21D":"21d","22B":"22b",
    "24A":"24a","24B":"24b","24C":"24c","24D":"24d","24F":"24f","24G":"24g","24H":"24h","24I":"24i","24J":"24j",
    "26B":"26b","28B":"28b","28C":"28c",
    "30A":"30a","30C":"30c","30D":"30d","30E":"30e","30F":"30f","30G":"30g",
    "32A":"32a","32B":"32b",
    "33A":"33a","35B":"35b","36A":"36a","36B":"36b","36C":"36c","36D":"36d",
    "39C":"39c","39D":"39d",
    "40B":"40b","42B":"42b","44A":"44a","45A":"45a","46B":"46b","57A":"57a","66B":"66b",
}


def build_system(n):
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())

    all_rows = [(cls, names.index(GAP_MAPPING[cls])) for cls in OUR_CLASSES]
    rat = [i for i in range(194)
           if all(isinstance(ct[i][idx], int) for _, idx in all_rows)]
    pairs = {}
    for i in rat:
        key = (dims[i], tuple(ct[i][idx] for _, idx in all_rows))
        pairs.setdefault(key, []).append(i)
    galois_pairs = {i: group[0] for group in pairs.values()
                    if len(group) > 1 for i in group}
    unique_rep = {group[0]: group for group in pairs.values() if len(group) > 1}

    j_n = j_coeffs[str(n)]
    rational_unknowns = [i for i in rat if dims[i] <= j_n]
    merged = []
    seen = set()
    for i in rational_unknowns:
        rep = galois_pairs.get(i, i)
        if rep not in seen:
            seen.add(rep)
            group = unique_rep.get(rep, [rep])
            group = [g for g in group if g in rational_unknowns]
            merged.append((rep, group))

    t_n = {"1A": j_n}
    for cls in OUR_CLASSES[1:]:
        path = ROOT / "data/mckay_thompson" / f"{cls}.json"
        if path.exists():
            v = json.loads(path.read_text())["coefficients"].get(str(n))
            if v is not None:
                t_n[cls] = v

    A, b = [], []
    for cls in OUR_CLASSES:
        if cls not in t_n:
            continue
        gap_idx = names.index(GAP_MAPPING[cls])
        row = [sum(ct[g][gap_idx] for g in group) for rep, group in merged]
        A.append(row)
        b.append(t_n[cls])

    return A, b, merged, j_n, dims


def main():
    n = 25
    A, b, merged, j_n, dims = build_system(n)
    print(f"n={n}: {len(A)}x{len(A[0])}, j_n={j_n}")

    # Build Sage matrix over Z
    t0 = time.time()
    A_sage = matrix(ZZ, A)
    b_sage = vector(ZZ, b)
    print(f"Matrix built: {time.time()-t0:.2f}s")

    # Solve Ax = b over Z (Sage's solve_right handles rectangular integer systems)
    t0 = time.time()
    try:
        x_int = A_sage.solve_right(b_sage)
        print(f"solve_right: {time.time()-t0:.2f}s")
        print(f"x_int type: {type(x_int).__name__}")
        # Check integer
        x_list = list(x_int)
        all_int = all(v in ZZ for v in x_list)
        print(f"all integer: {all_int}")
        if all_int:
            x_list = [int(v) for v in x_list]
            neg = sum(1 for v in x_list if v < 0)
            total = sum(x_list[j] * sum(dims[i] for i in merged[j][1]) for j in range(len(merged)))
            print(f"negative: {neg}, total_dim: {total}, j_n: {j_n}, match: {total == j_n}")
    except Exception as e:
        print(f"solve_right error: {e}")


if __name__ == "__main__":
    main()
