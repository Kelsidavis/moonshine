# GAP script: extract Monster character table in a strictly parseable format.
# Each data value is emitted on its own line. Section headers are ## lines.
# Usage: gap -q -b scripts/extract_monster_v2.g > /tmp/monster_v2.txt

LoadPackage("ctbllib");
ct := CharacterTable("M");

SetPrintFormattingStatus("*stdout*", false);

Print("## CLASS_NAMES\n");
for n in ClassNames(ct) do Print(n, "\n"); od;

Print("## ORDERS\n");
for o in OrdersClassRepresentatives(ct) do Print(o, "\n"); od;

Print("## CENTRALIZER_ORDERS\n");
for c in SizesCentralizers(ct) do Print(c, "\n"); od;

Print("## IRREP_DIMS\n");
for chi in Irr(ct) do Print(chi[1], "\n"); od;

Print("## CHARACTER_TABLE\n");
# Emit each row as: "# ROW i\n" followed by 194 values one per line.
irr := Irr(ct);
for i in [1..Length(irr)] do
    Print("# ROW ", i, "\n");
    chi := irr[i];
    for j in [1..Length(chi)] do
        Print(chi[j], "\n");
    od;
od;

Print("## DONE\n");
QUIT;
