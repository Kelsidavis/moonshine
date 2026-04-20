# Can GAP's ctbllib give us the published T_{11A} (McKay-Thompson series)?
# Try ClassMultCoefficient, ATLASCharacterTable, etc.
LoadPackage("ctbllib");

ct := CharacterTable("M");
Print("## CharacterTable(\"M\") attributes (re-probe)\n");
for attr in KnownAttributesOfObject(ct) do
    Print("  ", attr, "\n");
od;

# The ctbllib has moonshine data via the character table library entries
# for V^\natural decompositions.
# GAP: try MoonshineMckayThompson or similar

# Check for symbol starting with "AtlasMckay" or "MoonshineSeries" in loaded functions
Print("\n## Matching identifiers:\n");
for n in NamesGVars() do
    lname := LowercaseString(n);
    if PositionSublist(lname, "moonshine") <> fail
       or (PositionSublist(lname, "thompson") <> fail and IsString(lname))
       or (PositionSublist(lname, "mckay") <> fail and IsString(lname)) then
        Print("  ", n, "\n");
    fi;
od;

QUIT;
