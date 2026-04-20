"""Parse the v2 GAP output (/tmp/monster_v2.txt, one value per line) into
structured JSON at data/monster_character_full.json.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RAW = Path("/tmp/monster_v2.txt")
OUT = ROOT / "data" / "monster_character_full.json"


def parse() -> dict:
    lines = RAW.read_text().splitlines()

    sections: dict[str, list[str]] = {}
    current = None
    rows: list[list[str]] = []
    row_buf: list[str] | None = None

    for line in lines:
        if line.startswith("## "):
            # Finalize pending row if any
            if row_buf is not None:
                rows.append(row_buf)
                row_buf = None
            current = line[3:].strip()
            sections[current] = []
            continue
        if line.startswith("# ROW "):
            if row_buf is not None:
                rows.append(row_buf)
            row_buf = []
            continue
        if row_buf is not None:
            row_buf.append(line.strip())
        elif current is not None:
            val = line.strip()
            if val:
                sections[current].append(val)

    if row_buf is not None:
        rows.append(row_buf)

    # Clean up sections
    for k in list(sections.keys()):
        sections[k] = [v for v in sections[k] if v]

    return {"sections": sections, "rows": rows}


def to_int_or_str(s: str):
    try:
        return int(s)
    except ValueError:
        return s


def main() -> None:
    parsed = parse()
    sections = parsed["sections"]
    rows = parsed["rows"]

    class_names = sections["CLASS_NAMES"]
    orders = [int(x) for x in sections["ORDERS"]]
    centralizer_orders = [int(x) for x in sections["CENTRALIZER_ORDERS"]]
    irrep_dims = [int(x) for x in sections["IRREP_DIMS"]]

    assert len(class_names) == 194
    assert len(orders) == 194
    assert len(centralizer_orders) == 194
    assert len(irrep_dims) == 194
    assert len(rows) == 194, f"got {len(rows)} rows"

    char_table = []
    non_int = 0
    for row in rows:
        assert len(row) == 194, f"row has {len(row)} entries"
        parsed_row = [to_int_or_str(v) for v in row]
        char_table.append(parsed_row)
        non_int += sum(1 for v in parsed_row if not isinstance(v, int))

    print(f"194 classes x 194 irreps. Non-integer entries: {non_int}")

    payload = {
        "_comment": "Full Monster character table from GAP's CharacterTable(\"M\"), extracted iter 31.",
        "_source": "GAP 4.15 ctbllib. Authoritative Livingstone-Fischer (1979) Monster character table.",
        "class_names": class_names,
        "orders": orders,
        "centralizer_orders": centralizer_orders,
        "irrep_dims": irrep_dims,
        "character_table": char_table,
    }
    OUT.write_text(json.dumps(payload))
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
