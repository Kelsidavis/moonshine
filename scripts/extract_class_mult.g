# Extract Monster class-multiplication coefficients for specific pairs.
# For pair (a, b), find all classes c with k_{a,b}^c > 0 and output the values.
LoadPackage("ctbllib");
ct := CharacterTable("M");

pairs := [["2a", "3a"], ["2a", "2b"], ["3a", "5a"], ["2a", "2a"], ["7a", "7a"]];

class_names := ClassNames(ct);

Print("## CLASS_MULT_DATA\n");
for pair in pairs do
    a := pair[1]; b := pair[2];
    ia := Position(class_names, a);
    ib := Position(class_names, b);
    for ic in [1..194] do
        c := class_names[ic];
        k := ClassMultiplicationCoefficient(ct, ia, ib, ic);
        if k > 0 then
            Print(a, ",", b, ",", c, ",", k, "\n");
        fi;
    od;
od;

Print("## DONE\n");
QUIT;
