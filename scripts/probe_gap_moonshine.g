# Probe what moonshine-related data GAP's ctbllib exposes.
LoadPackage("ctbllib");

ct := CharacterTable("M");

# Look for specific moonshine-related globals
Print("## Globals containing 'Moonshine', 'McKay', 'Thompson':\n");
globals := NamesGVars();
relevant := Filtered(globals, n -> PositionSublist(n, "Moonshine") <> fail
                               or PositionSublist(n, "McKay") <> fail
                               or PositionSublist(n, "Thompson") <> fail);
for r in relevant do
    Print("  ", r, "\n");
od;

# Attributes on the Monster CT
Print("\n## Known attributes on CharacterTable(\"M\"):\n");
for attr in KnownAttributesOfObject(ct) do
    Print("  ", attr, "\n");
od;

# List supported tables in ctbllib
Print("\n## ctbllib tables with 'M' or 'monster' in name:\n");
all_tables := AllCharacterTableNames();
m_related := Filtered(all_tables, n -> n = "M" or
                                        PositionSublist(LowercaseString(n), "monster") <> fail);
for n in m_related do
    Print("  ", n, "\n");
od;

QUIT;
