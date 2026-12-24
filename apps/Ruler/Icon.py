"""Ruler: a maple rule with a sliding red index and a brass thumbscrew."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Ruler", tile=TILES["sand"],
    main="#CDB892", main2="#E1D4BD", main3="#9E8E73", accent=ACCENTS["lingonberry"], muted="#E1D4BD",
    parts=parts,
    tools=(
        Tool("ruler", 512, 512, 45),
    ),
    relief={},
    print=Print(plate="Ruler.jpg", crop=(214, 238, 905), erase=[(95, 905, 155, 250)],
                plant=("Pimpinella anisum", "anise")),
)
