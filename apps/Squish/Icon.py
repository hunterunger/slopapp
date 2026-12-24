"""Squish: a landscape print between two jaws of a miniature press."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Squish", tile=TILES["cloudberry"],
    main="#DE9F57", main2="#EAC8A0", main3="#365957", accent=ACCENTS["lingonberry"], muted="#EED8BC",
    parts=parts,
    tools=(Tool("press", 512, 512, 0),),
    relief={},
    print=Print(plate="Squish.jpg", crop=(300, 250, 850),
                erase=[(840, 140, 500, 420), (1060, 620, 160, 260), (660, 120, 120, 150), (310, 770, 70, 130)],
                plant=("Punica granatum", "pomegranate")),
)
