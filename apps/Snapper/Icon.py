"""Snapper: A terracotta leather camera with an iris behind coated glass."""
from herbarium import *


def parts():
    return [Part("band", rect(-64, 416, 1152, 256), "main3", 2, on="tile")]


SPEC = Spec(
    name="Snapper", tile=TILES["clay"],
    main="#C4704F", main2="#E5B9A4", main3="#8F4B33", accent=ACCENTS["ochre"], muted="#E8DCC8",
    parts=parts,
    tools=(Tool("camera", 512, 512, 0),),
    relief={},
    print=Print(plate="Snapper.jpg", crop=(250, 150, 1000), erase=[(1150, 0, 300, 1300)],
                plant=("Malva sylvestris", "common mallow")),
)
