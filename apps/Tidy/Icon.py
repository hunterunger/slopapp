"""Tidy: a red app and its files falling into a fluted enamel wastebasket."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Tidy", tile=TILES["pine"],
    main="#3F5E4E", main2="#E3B455", main3="#2A4236", accent=ACCENTS["lingonberry"], muted="#88A296",
    parts=parts,
    tools=(Tool("wastebasket", 512, 512, 0),),
    relief={},
    print=Print(plate="Tidy.jpg", crop=(100, 40, 1150), erase=[(900, 0, 574, 240)],
                plant=("Dryopteris filix-mas", "male fern")),
)
