"""Tally: a spiral ledger adding two figures and highlighting their sum."""
from herbarium import *


def parts():
    return [Part("sheet", rect(128, 160, 768, 960, 64), "surface", 2)]


SPEC = Spec(
    name="Tally", tile=TILES["rye"],
    main="#B8955F", main2="#D6C2A3", main3="#8F764F", accent=ACCENTS["lingonberry"], muted="#E6D9C3",
    dark={"surface": "#35322D"},   # the dark rye tile sits too close to the standard dark sheet
    parts=parts,
    tools=(Tool("ledger", 512, 512, 0),),
    relief={"sheet": ("paper", 36, 6)},
    print=Print(plate="Tally.jpg", crop=(97, 169, 870), erase=[(109, 604, 205, 435), (665, 810, 157, 242)],
                on="sheet",
                plant=("Brassica nigra", "black mustard")),
)
