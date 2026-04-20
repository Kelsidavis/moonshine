# GAP script: extract the Monster character table to JSON-ish text
# Usage: gap -q -b scripts/extract_monster_char_table.g

LoadPackage("ctbllib");

ct := CharacterTable("M");

Print("# Monster character table export\n");
Print("# Classes: ", NrConjugacyClasses(ct), "\n");
Print("# Irreps:  ", Length(Irr(ct)), "\n");

# Class names
Print("\n## CLASS_NAMES\n");
names := ClassNames(ct);
for i in [1..Length(names)] do
    Print(names[i]);
    if i < Length(names) then Print(","); fi;
od;
Print("\n");

# Orders of class representatives
Print("\n## ORDERS\n");
ords := OrdersClassRepresentatives(ct);
for i in [1..Length(ords)] do
    Print(ords[i]);
    if i < Length(ords) then Print(","); fi;
od;
Print("\n");

# Centralizer orders
Print("\n## CENTRALIZER_ORDERS\n");
cens := SizesCentralizers(ct);
for i in [1..Length(cens)] do
    Print(cens[i]);
    if i < Length(cens) then Print(","); fi;
od;
Print("\n");

# Irreducible character degrees
Print("\n## IRREP_DIMS\n");
dims := CharacterDegrees(ct);
# CharacterDegrees returns pairs [d, count]; we want the full list
full_dims := [];
for pair in dims do
    for j in [1..pair[2]] do
        Add(full_dims, pair[1]);
    od;
od;
# Actually we want dims in the natural order of Irr(ct), not grouped
irr := Irr(ct);
full_dims := List(irr, chi -> chi[1]);
for i in [1..Length(full_dims)] do
    Print(full_dims[i]);
    if i < Length(full_dims) then Print(","); fi;
od;
Print("\n");

# Full character table as a matrix (row = irrep, col = class)
# Write one row per line, comma-separated
Print("\n## CHARACTER_TABLE\n");
for i in [1..Length(irr)] do
    chi := irr[i];
    for j in [1..Length(chi)] do
        # Convert to string — GAP handles cyclotomic algebraic integers which
        # we'll just print as GAP's default representation (integers for rational
        # characters, E(n) notation for roots of unity).
        Print(chi[j]);
        if j < Length(chi) then Print(","); fi;
    od;
    Print("\n");
od;

Print("\n## DONE\n");
QUIT;
