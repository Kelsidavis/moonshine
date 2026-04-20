"""Parse the raw GAP output of CharacterTable("M") into structured JSON.

Input : /tmp/monster_raw.txt (from scripts/extract_monster_char_table.g)
Output: data/monster_character_full.json
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RAW = Path("/tmp/monster_raw.txt")
OUT = ROOT / "data" / "monster_character_full.json"


def read_section(text: str, header: str) -> str:
    """Return the text between `## header` and the next `##` marker."""
    idx = text.find(f"## {header}")
    if idx < 0:
        raise ValueError(f"section {header} not found")
    start = idx + len(f"## {header}")
    next_idx = text.find("##", start)
    return text[start:next_idx].strip()


def parse_commasep(s: str) -> list[str]:
    # GAP sometimes prints a trailing backslash-newline continuation; join lines.
    s = s.replace("\\\n", "").replace("\n", "")
    return [tok.strip() for tok in s.split(",") if tok.strip()]


def parse_int_or_gap_expr(tok: str) -> int | str:
    """Most Monster characters are rational integers (the Monster is 'rational').
    If parsing fails, keep the GAP expression verbatim for later interpretation."""
    try:
        return int(tok)
    except ValueError:
        return tok


def main() -> None:
    text = RAW.read_text()

    class_names = parse_commasep(read_section(text, "CLASS_NAMES"))
    orders = [int(x) for x in parse_commasep(read_section(text, "ORDERS"))]
    centralizer_orders = [int(x) for x in parse_commasep(read_section(text, "CENTRALIZER_ORDERS"))]
    irrep_dims = [int(x) for x in parse_commasep(read_section(text, "IRREP_DIMS"))]

    assert len(class_names) == 194
    assert len(orders) == 194
    assert len(centralizer_orders) == 194
    assert len(irrep_dims) == 194

    # Character table: 194 rows, each 194 entries.
    # GAP wraps long lines at 80 cols with trailing ",\n". We can't split on
    # newlines. Instead: each row ends with \n NOT preceded by ",". Lines
    # that end with "," are continuations.
    ct_section = read_section(text, "CHARACTER_TABLE")
    lines = ct_section.splitlines()
    rows_text: list[str] = []
    buf = ""
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Strip any trailing backslash (shouldn't occur here, but be safe)
        if line.endswith("\\"):
            line = line[:-1]
        buf += line
        if line.endswith(","):
            continue  # continuation
        rows_text.append(buf)
        buf = ""
    if buf:
        rows_text.append(buf)

    assert len(rows_text) == 194, f"expected 194 character rows, got {len(rows_text)}"

    char_table: list[list] = []
    non_int_count = 0
    for row in rows_text:
        entries = [parse_int_or_gap_expr(tok) for tok in parse_commasep(row)]
        assert len(entries) == 194, f"row has {len(entries)} entries"
        char_table.append(entries)
        non_int_count += sum(1 for e in entries if not isinstance(e, int))

    print(f"Parsed {len(char_table)} rows. Non-integer entries: {non_int_count}")
    # If 0, the Monster character table is fully rational (as known).

    payload = {
        "_comment": "Full Monster character table extracted from GAP's CharacterTable(\"M\"). 194 conjugacy classes, 194 irreducible representations.",
        "_source": "GAP 4.15 ctbllib package. Authoritative Livingstone-Fischer (1979) values.",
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
